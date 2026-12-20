create table if not exists public.user_data (
  user_id uuid primary key references auth.users(id) on delete cascade,
  state jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

alter table public.user_data enable row level security;

grant select, insert, update, delete on public.user_data to authenticated;

drop policy if exists "Users can read their own MoneyTrail data" on public.user_data;
create policy "Users can read their own MoneyTrail data"
  on public.user_data for select to authenticated
  using (auth.uid() = user_id);

drop policy if exists "Users can create their own MoneyTrail data" on public.user_data;
create policy "Users can create their own MoneyTrail data"
  on public.user_data for insert to authenticated
  with check (auth.uid() = user_id);

drop policy if exists "Users can update their own MoneyTrail data" on public.user_data;
create policy "Users can update their own MoneyTrail data"
  on public.user_data for update to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

drop policy if exists "Users can delete their own MoneyTrail data" on public.user_data;
create policy "Users can delete their own MoneyTrail data"
  on public.user_data for delete to authenticated
  using (auth.uid() = user_id);
