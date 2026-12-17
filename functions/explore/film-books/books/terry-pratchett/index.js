// The Pages build may omit the repository-root _headers file.
// Keep the tribute on this single page and preserve the static asset response.
export async function onRequest(context) {
  const response = await context.next();
  if (response.status !== 200 || !response.headers.get('content-type')?.startsWith('text/html')) {
    return response;
  }
  const page = new Response(response.body, response);
  page.headers.set('X-Clacks-Overhead', 'GNU Terry Pratchett');
  return page;
}
