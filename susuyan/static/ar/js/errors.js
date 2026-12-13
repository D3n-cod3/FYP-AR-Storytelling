// Module 7: spotting failed server answers, and saying what went wrong in words a pupil understands.

// What's wrong with a fetch() response: null (fine), "logged-out" or "server".
// When the login has expired, the server sends the browser to the login page, which arrives as a
// normal-looking HTML page instead of JSON, so that is treated as "logged-out" too.
export function problemWith(response) {
  const type = (response.headers && response.headers.get("content-type")) || "";
  if (response.redirected || !type.includes("application/json")) return "logged-out";
  if (!response.ok) return "server";
  return null;
}

// The message to show for an error thrown while talking to the server.
export function friendlyMessage(error) {
  if (error && error.kind === "logged-out") return "Your login has ended. Please log in again, then come back to AR.";
  return "Couldn't reach Susuyan. Check the internet and try again.";
}
