// Cloudflare Worker that triggers the profile refresh between GitHub's
// delayed scheduled runs. Deploy with `wrangler deploy` after setting the
// GITHUB_TOKEN secret (fine-grained PAT with Contents: read and write).
export default {
  async scheduled(_controller, env, ctx) {
    ctx.waitUntil(refresh(env));
  },

  async fetch(_request, env) {
    try {
      await refresh(env);
      return new Response('Profile refresh dispatched\n', { status: 202 });
    } catch (error) {
      return new Response(`${error.message}\n`, { status: 502 });
    }
  },
};

async function refresh(env) {
  if (!env.GITHUB_TOKEN) {
    throw new Error('GITHUB_TOKEN secret is not configured');
  }

  const response = await fetch('https://api.github.com/repos/meetreloot/meetreloot/dispatches', {
    method: 'POST',
    headers: {
      Accept: 'application/vnd.github+json',
      Authorization: `Bearer ${env.GITHUB_TOKEN}`,
      'Content-Type': 'application/json',
      'User-Agent': 'meetreloot-profile-refresh',
    },
    body: JSON.stringify({ event_type: 'profile-stats' }),
  });

  if (!response.ok) {
    throw new Error(`GitHub API returned ${response.status}: ${await response.text()}`);
  }
}
