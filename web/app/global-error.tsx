"use client";

/**
 * The last catcher. A throw inside a React render takes the page down before
 * any handler of ours runs, so Next hands it here and Sentry hears about it.
 *
 * The Sentry wizard wrote the first version of this file. The rest of what it
 * wrote was for a server, and this site has none after the build.
 */
import * as Sentry from "@sentry/nextjs";
import NextError from "next/error";
import { useEffect } from "react";

export default function GlobalError({
  error,
}: {
  error: Error & { digest?: string };
}) {
  useEffect(() => {
    Sentry.captureException(error);
  }, [error]);

  return (
    <html lang="en">
      <body>
        {/* Next's own error page. The App Router gives a render error no
        status code, so 0 asks for the plain message. */}
        <NextError statusCode={0} />
      </body>
    </html>
  );
}
