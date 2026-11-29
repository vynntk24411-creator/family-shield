
BEGIN;

INSERT INTO public.users (
    user_id,
    display_name,
    phone_masked
)
SELECT
    id,
    CASE
        WHEN email = 'owner@example.com'
            THEN 'Bà Hoa'
        WHEN email = 'helper@example.com'
            THEN 'Chị Lan'
    END,
    NULL
FROM auth.users
WHERE email IN (
    'owner@example.com',
    'helper@example.com'
)
ON CONFLICT (user_id)
DO UPDATE SET
    display_name = EXCLUDED.display_name;

COMMIT;
