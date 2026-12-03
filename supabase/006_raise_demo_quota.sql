-- 006: Nâng hạn mức AI cho giai đoạn giám khảo chấm thử (lời kể tự do).
-- Hạn mức cũ: 30 lượt/ngày cho TOÀN hệ thống -> dễ hết khi nhiều người thử cùng lúc.
-- Hạn mức mới: 200 lượt/ngày toàn hệ thống, vẫn giữ 5 lượt/hồ sơ.
-- Chạy trong Supabase > SQL Editor. Có thể chạy lại nhiều lần.
BEGIN;
ALTER TABLE public.ai_demo_daily DROP CONSTRAINT IF EXISTS ai_demo_daily_calls_check;
ALTER TABLE public.ai_demo_daily ADD CONSTRAINT ai_demo_daily_calls_check CHECK (calls BETWEEN 0 AND 200);

CREATE OR REPLACE FUNCTION public.reserve_ai_demo_call(p_case_id uuid,p_user_id uuid)
RETURNS uuid LANGUAGE plpgsql SECURITY INVOKER SET search_path=public AS $$
DECLARE aid uuid;
BEGIN
  PERFORM pg_advisory_xact_lock(817263);
  PERFORM 1 FROM cases WHERE case_id=p_case_id AND owner_id=p_user_id AND deleted_at IS NULL AND status <> 'closed' AND retention_until>now() FOR UPDATE;
  IF NOT FOUND THEN RETURN NULL; END IF;
  IF NOT EXISTS (SELECT 1 FROM consents WHERE case_id=p_case_id AND user_id=p_user_id AND purpose='ai_analysis' AND withdrawn_at IS NULL) THEN RETURN NULL; END IF;
  IF (SELECT count(*) FROM ai_analyses WHERE case_id=p_case_id)>=5 THEN RETURN NULL; END IF;
  INSERT INTO ai_demo_daily(day,calls) VALUES (CURRENT_DATE,0) ON CONFLICT DO NOTHING;
  UPDATE ai_demo_daily SET calls=calls+1 WHERE day=CURRENT_DATE AND calls<200;
  IF NOT FOUND THEN RETURN NULL; END IF;
  INSERT INTO ai_analyses(case_id,status) VALUES(p_case_id,'processing') RETURNING analysis_id INTO aid;
  RETURN aid;
END; $$;
REVOKE ALL ON FUNCTION public.reserve_ai_demo_call(uuid,uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.reserve_ai_demo_call(uuid,uuid) TO service_role;
COMMIT;
