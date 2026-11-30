BEGIN;
CREATE TABLE IF NOT EXISTS public.ai_demo_daily(day date PRIMARY KEY,calls integer NOT NULL CHECK(calls BETWEEN 0 AND 30));
CREATE OR REPLACE FUNCTION public.reserve_ai_demo_call(p_case_id uuid,p_user_id uuid)
RETURNS uuid LANGUAGE plpgsql SECURITY INVOKER SET search_path=public AS $$
DECLARE aid uuid;
BEGIN
  PERFORM pg_advisory_xact_lock(817263);
  PERFORM 1 FROM cases WHERE case_id=p_case_id AND owner_id=p_user_id AND deleted_at IS NULL AND status <> 'closed' AND retention_until>now() FOR UPDATE;
  IF NOT FOUND THEN RETURN NULL; END IF;
  IF NOT EXISTS (SELECT 1 FROM consents WHERE case_id=p_case_id AND user_id=p_user_id AND purpose='ai_analysis' AND withdrawn_at IS NULL) THEN RETURN NULL; END IF;
  IF (SELECT count(*) FROM ai_analyses WHERE case_id=p_case_id)>=5 THEN RETURN NULL; END IF;
  -- Persistent daily quota independent of deleting cases.
  INSERT INTO ai_demo_daily(day,calls) VALUES (CURRENT_DATE,0) ON CONFLICT DO NOTHING;
  UPDATE ai_demo_daily SET calls=calls+1 WHERE day=CURRENT_DATE AND calls<30;
  IF NOT FOUND THEN RETURN NULL; END IF;
  INSERT INTO ai_analyses(case_id,status) VALUES(p_case_id,'processing') RETURNING analysis_id INTO aid;
  RETURN aid;
END; $$;
ALTER TABLE public.ai_demo_daily ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.ai_demo_daily FROM PUBLIC,anon,authenticated;
GRANT SELECT,INSERT,UPDATE ON public.ai_demo_daily TO service_role;
REVOKE ALL ON FUNCTION public.reserve_ai_demo_call(uuid,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.reserve_ai_demo_call(uuid,uuid) TO service_role;
COMMIT;
