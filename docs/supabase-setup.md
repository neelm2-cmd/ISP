# MoneyTrail Supabase setup

MoneyTrail stores the signed-in user's complete workspace as one JSONB row. The `user_data` table is protected by row-level security so each authenticated user can read and change only the row whose `user_id` matches their Supabase Auth ID.

## Create the India-region project

Create a new Supabase project and choose an India region (Mumbai or the India region offered in the project form). The existing `MoneyTrail` project was created in West EU and must not be used for real finance data. Keep it unused until the new project is working; deleting it is a separate, irreversible dashboard action.

## Create the table

In the new project, open **SQL Editor**, paste and run [`supabase-user-data.sql`](supabase-user-data.sql).

## Configure Google sign-in

1. In Supabase, open **Authentication → Sign In / Providers → Google**, enable Google, and enter the existing Google OAuth Web Client ID and its client secret. Supabase shows a project-specific callback URL on this screen.
2. In Google Cloud Console → **APIs & Services → Credentials**, open the same OAuth Web client and add the callback URL from Supabase under **Authorized redirect URIs**. Do not paste the client secret into MoneyTrail, source control, or chat.
3. In Supabase **Authentication → URL Configuration**, set the Site URL to `https://isp-lovat.vercel.app` and add `https://isp-lovat.vercel.app/app/` to the redirect URL allow list. Add the local app URL only if local development is needed.

## Configure Vercel

In the Vercel project serving `isp-lovat.vercel.app`, add these Production environment variables using the new project's values:

- `SUPABASE_URL`: the new project URL, such as `https://<new-project-ref>.supabase.co`
- `SUPABASE_ANON_KEY`: its public/publishable API key (`sb_publishable_...` or legacy anon key)

Never use a `service_role` or `sb_secret_...` key in these variables. The app only needs the public key because row access is checked by Supabase Auth and RLS.

After the environment values are saved, redeploy the site. Then try **Continue with Google**, add a test transaction, refresh the page, and confirm it remains in the signed-in workspace.
