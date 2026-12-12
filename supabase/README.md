# Database scripts

Run each file in Supabase → SQL Editor → New query → paste the whole file → Run.

## Setting up a new organisation (empty Supabase project)

1. `new-project.sql` — creates the data table
2. `lockdown.sql` — locks the table; all access goes through server functions
3. `member-admin.sql` — admin is a tick-box on a member
4. `pin-reset.sql` — Forgot PIN with security question + date of birth
5. `save-permissions.sql` — who may save which data
5a. `sankalpam-private.sql` — Sankalpam details and donor contacts for admins; Rota Leads only this week's sponsors
5b. `donor-master-private.sql` — donors' Gift Aid address and notes, and monthly standing orders, for admins only
5c. `visitors.sql` — visitor QR code: newcomers see the temple pages without signing in, register for WhatsApp/weekly email, ask to volunteer, book a pooja, give feedback
5d. `audit-log.sql` — audit log: sign-ins, failed sign-ins, every saved change and screen actions; nobody can edit or delete it. Run it last, and again if pin-reset.sql or lockdown.sql is ever re-run (they replace rota_login / _rota_session)
5e. `register-link.sql` — Register becomes a request: the admin picks who it is (an existing member keeps their id, name and role) or approves them as a new volunteer; members can't rename themselves. Run after audit-log.sql. It holds the current rota_register and rota_login
5f. `rota-own-days.sql` — Rota Leads (and everyone who is not an admin) change only their own rota days; on other days only their own requests, activity offers and week confirmations are taken, the rest stays as stored. Run after audit-log.sql.
6. `first-admin.sql` — lets the first admin in

Then:

7. The first admin registers in the app (Register on the sign-in screen).
8. In a new SQL query: `select rota_set_member_admin('their email');`
   This approves them and makes them admin.
9. They sign in, set up their security question, and add everything else
   (Settings, logo, members, special occasions…) from the Admin tab.

## Handy one-liners (SQL Editor only — not callable from the app)

- Make / remove an admin: `select rota_set_member_admin('name or email');` · `select rota_set_member_admin('name or email', false);`
- Set anyone's PIN: `select rota_set_member_pin('name or email', '1234');`
