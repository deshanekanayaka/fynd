# Deploy the catalog to the public address

This page is for the owner, who pushes the built pages from the laptop to Vercel.

The catalog is a folder of files. Nothing of Fynd runs on the internet, so a deploy is one
upload of one folder. Build and deploy stay apart, which lets you read the pages on the
laptop before anybody else can.

## Before you start

- You are signed in to Vercel on this machine. Run `npx vercel whoami` inside `web/`. It
  prints `deshanekanayaka`.
- The Vercel project is called `fynd`, and it lives in the team
  `deshans-projects-0e644e8e`. The account holds a second team, so every command that makes
  or links a project carries `--scope deshans-projects-0e644e8e`.
- `DATABASE_URL` is set in `.env`, because step 1 reads the database.
- Node and npm are installed, and `npm install` ran once inside `web/`.

## Steps

1. Write every published idea to the file the pages read.

       uv run fynd export

   The command prints how many ideas it wrote. If it prints 0 published ideas, the site goes
   out empty. To publish the four example ideas instead, run
   `cp web/data/site.example.json web/data/site.json`.

   If the command ends with an error, stop here. It writes nothing, so the old file stays,
   and a build now sends the old catalog out again under today's date.

2. Build the pages.

       cd web && npm run build

   The build writes the folder `web/out`. It reads the JSON file and asks no database.

3. Point the built folder at the Vercel project.

       npx vercel link --yes --project fynd --scope deshans-projects-0e644e8e --cwd out

   You repeat this step on every deploy. The build deletes and rewrites `web/out`, so the
   link inside it does not survive.

4. Delete the token file that step 3 writes.

       rm -f out/.env.local

   Step 5 uploads every file in the folder. The token in `out/.env.local` belongs to your
   Vercel account, so it must never reach the public site.

5. Push the whole folder.

       test -f out/.vercel/project.json && npx vercel deploy out --prod --yes

   The test is there because of what happens without it. If the link of step 3 is missing,
   `--yes` makes the tool answer its own questions. It then makes a second project named
   after the folder, pushes to a new address, and prints no error, while the real address
   keeps serving the build before this one.

   The command prints the public address. The whole folder goes up every time, so a push
   that fails halfway is safe to run again. Two pushes of one folder leave one site.

6. Open the address. Read the home page, one field page and one idea page.

7. Stop the database and read the same three pages again.

## The address

The catalog is at https://fynd-vert.vercel.app. The Vercel project is `fynd`, and every
deploy also gets its own address, which the command prints beside the production one.

## How to tell it worked

The three pages open at the public address while the database is stopped.
