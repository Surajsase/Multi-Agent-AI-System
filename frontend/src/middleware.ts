import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

// Add the routes you want to protect here
const protectedRoutes = ['/', '/projects', '/agents', '/workflows', '/executions', '/settings', '/sandbox'];
const authRoutes = ['/login', '/register', '/forgot-password'];

export function middleware(request: NextRequest) {
  const authCookie = request.cookies.get('nexus_auth_token')?.value;
  const { pathname } = request.nextUrl;

  const isProtectedRoute = protectedRoutes.some(
    (route) => pathname === route || pathname.startsWith(`${route}/`) && route !== '/'
  ) || pathname === '/'; // Strict check for root to avoid overriding everything

  const isAuthRoute = authRoutes.some((route) => pathname.startsWith(route));

  // If attempting to access a protected route without a token, redirect to login
  if (isProtectedRoute && !authCookie) {
    const url = new URL('/login', request.url);
    url.searchParams.set('callbackUrl', encodeURI(request.url));
    return NextResponse.redirect(url);
  }

  // If attempting to access an auth route WITH a token, redirect to dashboard
  if (isAuthRoute && authCookie) {
    return NextResponse.redirect(new URL('/', request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     */
    '/((?!api|_next/static|_next/image|favicon.ico).*)',
  ],
};
