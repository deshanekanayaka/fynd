<!--
One purpose per pull request. A body that tells two stories is two pull
requests.
Title it like a sentence about the change, for example "Add the shortlist
export button". Never "Fixes".

Four sections, and nothing else. The diff already lists the files, so this
body answers the three things the diff cannot: what a reader sees differently,
what happened when it ran, and what was not checked.
-->

## Behavior

<!-- One bullet per thing a reader or downstream code sees differently, in
plain words. Say where you departed from the ticket, and why. Link the issue. -->
-

## Proof

<!-- Empirical evidence from a real run, a real test, or a real trace. A test
plan is not proof, and a promise is not proof. -->

- **Verification Command / Trace:**
- **Artifact:** <!-- The real output, pasted. Then one or two lines reading it
  back, so the numbers mean something to a reader who ran nothing. -->
- **Test Output:** <!-- The count. Then name the tests that break on a revert
  of this change. -->

## Risk

- **Surface:** <!-- Which part of Fynd, and which tables or routes. -->
- **Level:** <!-- Low / Ordinary / High, and one line of reasoning. -->

## Unknowns

<!-- Anything not verified, and why. Name the number that is still missing,
and where it belongs. If nothing is left unverified, write "None identified
within checks performed". -->
-
