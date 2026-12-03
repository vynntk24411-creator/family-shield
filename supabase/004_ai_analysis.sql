
BEGIN;

CREATE TABLE public.ai_analyses (
    analysis_id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    case_id UUID NOT NULL
        REFERENCES public.cases(case_id)
        ON DELETE CASCADE,

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN (
            'pending',
            'processing',
            'completed',
            'failed'
        )),

    model_version TEXT,

    result_json JSONB,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    completed_at TIMESTAMPTZ
);

CREATE INDEX idx_ai_analyses_case
ON public.ai_analyses(case_id);

ALTER TABLE public.ai_analyses
ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON TABLE public.ai_analyses
FROM PUBLIC, anon, authenticated;

GRANT SELECT, INSERT, UPDATE, DELETE
ON TABLE public.ai_analyses
TO service_role;

COMMIT;
