# External references

## Kinde system design video and board

- Video repo: https://github.com/ski043/kinde-systems-design
- Shared Excalidraw board (reference diagram, not editable by us): https://app.excalidraw.com/l/5ZAEJMPvulF/1vJuPhWa3zo
- Saved screenshots: [docs/reference/kinde-system-design/](reference/kinde-system-design/)
  - `marshaldesk-overview.png`, the worked example's full system overview. MarshalDesk is a fictitious AI support tool.
  - `middleware-ladder.png`, the four-step request check: session, organization, permission, entitlement.
  - `contract-first-api.png`, the API-contract-first teaching frame.

What Fynd takes from it: the drawing style, with one frame per concept, a short label under each box, and a legend. Fynd also takes the idea of a "middleware ladder," a numbered, in-order list of checks that every request passes through.

Fynd's own diagram will skip the parts of MarshalDesk that do not apply. These are Kinde (auth-as-a-service), Stripe billing, and the realtime chat layer, since Fynd has none of those.

Licence: not checked yet. Check the repository's licence file before you reuse any of its code or diagram source. The style alone is not enough to check.
