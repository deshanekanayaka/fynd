/**
 * Sentry in the browser, which is the only place a Fynd page can throw.
 *
 * The site is a static export, so no server and no edge runtime of ours runs
 * after the build. That is why this file has no `sentry.server.config.ts` and
 * no `sentry.edge.config.ts` beside it: both would initialise an SDK in a
 * runtime this project does not have.
 */
import * as Sentry from "@sentry/nextjs";

// Read at build time and baked into the bundle, which is what NEXT_PUBLIC_
// means. With no value the SDK never starts, so a developer build and a fork
// of this repository send nothing anywhere.
const dsn = process.env.NEXT_PUBLIC_SENTRY_DSN;

if (dsn) {
  Sentry.init({
    dsn,
    // Every page view in development, one in ten in production. The site is
    // twelve static pages, so a full sample buys repetition and not insight.
    tracesSampleRate: process.env.NODE_ENV === "development" ? 1.0 : 0.1,
    // The privacy page says Fynd builds no picture of a visitor. So the
    // visitor's address stays out, and session replay, which the Sentry guide
    // turns on by default, is left off.
    dataCollection: { userInfo: false },
    integrations: [
      // Reporting a bad idea needs this one, because the capture path lives
      // inside it: without it `captureFeedback` is undefined on the client
      // and every report is dropped with no error. Measured on 26 December,
      // when five reports returned a thank you and reached nobody.
      //
      // autoInject keeps Sentry's own floating widget off the page. The form
      // in web/app/report-problem.tsx is ours, so it asks for no name and no
      // email, and it carries no screenshot.
      Sentry.feedbackIntegration({ autoInject: false, enableScreenshot: false }),
    ],
  });
}

// App Router navigations become one trace each. Without this export a click
// from the home page to an idea page is invisible.
export const onRouterTransitionStart = Sentry.captureRouterTransitionStart;
