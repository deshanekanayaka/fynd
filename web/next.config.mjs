import { withSentryConfig } from "@sentry/nextjs/config";

/**
 * The build writes files and runs nothing afterwards. The 28 November
 * decision is that a shared proposal link has to work on its own, which a
 * real HTML file does and a browser route does not.
 */
const nextConfig = {
  // 'export' writes the whole site as files, one per page, and nothing of
  // Fynd stays awake to serve them. See trailingSlash below for the shape of
  // the file names.
  output: "export",
  // No image service is running after the build, so Next must not rewrite an
  // image tag into a request to one.
  images: { unoptimized: true },
  // Each page becomes domains/agriculture/index.html and the links point at
  // /domains/agriculture/. Without this the build writes
  // domains/agriculture.html while the links still ask for
  // /domains/agriculture, and then every link in the site is broken on any
  // host that serves the folder as it is. Measured on 24 December against
  // python3 -m http.server, which answered 301 and then 404.
  trailingSlash: true,
  // Pinned, because Turbopack otherwise looks upwards for a lock file and
  // can settle on a folder outside the repository, which makes the build
  // depend on what sits in the home directory of the machine it runs on.
  turbopack: { root: import.meta.dirname },
};

// Sentry reads the built files and uploads the source maps, so a stack trace
// in Sentry names a line of our code instead of a minified bundle. The upload
// needs SENTRY_AUTH_TOKEN. Without it the build still succeeds and the maps
// stay unsent, which is what a fork of this repository gets.
export default withSentryConfig(nextConfig, {
  org: "deshan-z3",
  project: "fynd",
  silent: !process.env.CI,
});
