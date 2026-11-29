
BEGIN;

-- =====================================================
-- FAMILY SHIELD
-- Migration 001: Core Database Schema
-- =====================================================

-- 1. USERS
-- Linked to Supabase Authentication

CREATE TABLE public.users (
    user_id UUID PRIMARY KEY
        REFERENCES auth.users(id) ON DELETE CASCADE,

    display_name TEXT NOT NULL,
    phone_masked TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 2. CASES
-- Central incident record

CREATE TABLE public.cases (
    case_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    owner_id UUID NOT NULL
        REFERENCES public.users(user_id),

    mode TEXT NOT NULL
        CHECK (mode IN ('suspect', 'incident')),

    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN (
            'draft',
            'analyzing',
            'analyzed',
            'coordinating',
            'exported',
            'closed'
        )),

    title TEXT NOT NULL DEFAULT 'Hồ sơ mới',

    amount_vnd BIGINT
        CHECK (amount_vnd >= 0),

    transferred_at TIMESTAMPTZ,

    triage_answers JSONB NOT NULL DEFAULT '{}',

    risk_level TEXT
        CHECK (risk_level IN (
            'very_suspicious',
            'suspicious',
            'needs_check',
            'insufficient_info'
        )),

    retention_until TIMESTAMPTZ NOT NULL
        DEFAULT (NOW() + INTERVAL '7 days'),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);


-- 3. EVIDENCE
-- Evidence metadata; files are stored in private Storage

CREATE TABLE public.evidence (
    evidence_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    case_id UUID NOT NULL
        REFERENCES public.cases(case_id) ON DELETE CASCADE,

    channel TEXT NOT NULL
        CHECK (channel IN (
            'call', 'zalo', 'sms', 'facebook',
            'bank', 'ewallet', 'app', 'other'
        )),

    type TEXT NOT NULL
        CHECK (type IN (
            'screenshot', 'receipt',
            'call_log', 'text_note'
        )),

    status TEXT NOT NULL DEFAULT 'uploaded'
        CHECK (status IN (
            'uploaded', 'processing',
            'readable', 'unreadable', 'rejected'
        )),

    storage_key TEXT UNIQUE,
    sha256 TEXT CHECK (
        sha256 IS NULL OR sha256 ~ '^[0-9a-f]{64}$'
    ),

    mime TEXT
        CHECK (mime IN ('image/png', 'image/jpeg')),

    size_bytes BIGINT
        CHECK (size_bytes BETWEEN 1 AND 5242880),

    label TEXT,
    ocr_text_masked TEXT,
    reject_reason TEXT,

    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CHECK (
        type = 'text_note'
        OR (
            storage_key IS NOT NULL
            AND sha256 IS NOT NULL
            AND mime IS NOT NULL
            AND size_bytes IS NOT NULL
        )
    )
);


-- 4. NARRATIVES
-- User stories after sensitive information masking

CREATE TABLE public.narratives (
    narrative_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    case_id UUID NOT NULL
        REFERENCES public.cases(case_id) ON DELETE CASCADE,

    text_masked TEXT NOT NULL,

    input_mode TEXT NOT NULL DEFAULT 'text'
        CHECK (input_mode IN ('text', 'voice')),

    quick_tags TEXT[] NOT NULL DEFAULT '{}',

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- 5. INVITATIONS
-- Sharing access for trusted family members

CREATE TABLE public.invitations (
    invite_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    case_id UUID NOT NULL
        REFERENCES public.cases(case_id) ON DELETE CASCADE,

    helper_user_id UUID
        REFERENCES public.users(user_id),

    helper_name TEXT NOT NULL,
    relation TEXT,
    phone_masked TEXT,

    token_hash TEXT NOT NULL UNIQUE,
    code_hash TEXT NOT NULL,

    scope TEXT NOT NULL DEFAULT 'summary'
        CHECK (scope IN ('summary', 'full')),

    allow_pdf BOOLEAN NOT NULL DEFAULT FALSE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    expires_at TIMESTAMPTZ NOT NULL
        DEFAULT (NOW() + INTERVAL '24 hours'),

    accepted_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    last_seen_at TIMESTAMPTZ,

    CHECK (expires_at > created_at)
);


-- 6. CONSENTS
-- User permission for processing and sharing data

CREATE TABLE public.consents (
    consent_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES public.users(user_id),

    case_id UUID
        REFERENCES public.cases(case_id) ON DELETE CASCADE,

    purpose TEXT NOT NULL
        CHECK (purpose IN (
            'ai_analysis',
            'share_with_helper',
            'export_document'
        )),

    notice_version TEXT NOT NULL,

    granted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    withdrawn_at TIMESTAMPTZ
);


-- =====================================================
-- 7. INDEXES
-- =====================================================

CREATE INDEX idx_cases_owner
    ON public.cases(owner_id);

CREATE INDEX idx_cases_retention
    ON public.cases(retention_until);

CREATE INDEX idx_evidence_case
    ON public.evidence(case_id);

CREATE INDEX idx_narratives_case
    ON public.narratives(case_id);

CREATE INDEX idx_invitations_case
    ON public.invitations(case_id);

CREATE INDEX idx_invitations_helper
    ON public.invitations(helper_user_id);

CREATE INDEX idx_consents_case
    ON public.consents(case_id);

CREATE INDEX idx_consents_user
    ON public.consents(user_id);


-- =====================================================
-- 8. AUTOMATIC UPDATE TIMESTAMP
-- =====================================================

CREATE FUNCTION public.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = ''
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_cases_updated_at
BEFORE UPDATE ON public.cases
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();


-- =====================================================
-- 9. ROW LEVEL SECURITY
-- Deny direct client access until policies are implemented
-- =====================================================

ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.cases ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.narratives ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.invitations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.consents ENABLE ROW LEVEL SECURITY;


-- Explicitly restrict direct access from frontend clients

REVOKE ALL ON TABLE
    public.users,
    public.cases,
    public.evidence,
    public.narratives,
    public.invitations,
    public.consents
FROM PUBLIC, anon, authenticated;


-- Grant access to the trusted server-side backend

GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE
    public.users,
    public.cases,
    public.evidence,
    public.narratives,
    public.invitations,
    public.consents
TO service_role;

COMMIT;
