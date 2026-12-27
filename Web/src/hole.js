// The black hole. Nothing here is a painted ring: every pixel follows its ray of light backwards along the real path round the hole
// (Schwarzschild, u'' = 3/2 u^2 - u). The arch over the top, the arc below, the hair-thin ring and the smeared stars come out by themselves.
// Lengths inside the shader are in radii of the hole. Colours and layout follow the reference sheet (references/5.webp).
import * as THREE from 'three'; import { tex } from './load.js'; import { U } from './materials.js';
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
/** The hole is far away and seen through a long lens (as on the sheet, where the disc ends in thin tips): angles near it are LENS times larger, all round the sky it evens out */
export const LENS = 2.75, squeeze = (t) => t * (1 / LENS + (1 - 1 / LENS) * THREE.MathUtils.smoothstep(t, .62, Math.PI));
// A path depends on one number only: how far beside the hole the light is aimed (b). So all paths are worked out once, here, and looked up in the shader.
// Columns: b from 0 to the limit where light is caught (left half), from there to BMAX (right half), finer and finer towards the limit. Rows: angle travelled round the hole. Value: 1 / distance. Last row: the angle at which the light leaves again
const BC = 1.5 * Math.sqrt(3), N = 512, PSI = 10.8, EPS = 1e-4, BMAX = 16, LM = Math.log(1 + BC / EPS), LP = Math.log(1 + (BMAX - BC) / EPS);
function paths() {
  const W = N * 2, d = new Float32Array(W * (N + 1)), h = PSI / (N - 1) / 4, f = (u) => u * (1.5 * u - 1);
  for (let i = 0; i < W; i++) {
    const out = i >= N, t = (out ? i - N : N - 1 - i) / (N - 1), e = EPS * (Math.exp(t * (out ? LP : LM)) - 1), b = Math.max(out ? BC + e : BC - e, 1e-3); let u = 0, v = 1 / b, end = 0, a = 0;
    for (let j = 0; j < N * 4 && !end; j++) { if (j < N) d[j * W + i] = u; for (let k = 0; k < 4 && !end; k++) { if (u > 1.4) { u = 1.5; continue; } const u0 = u, k1 = f(u), v2 = v + h / 2 * k1, k2 = f(u + h / 2 * v), v3 = v + h / 2 * k2, k3 = f(u + h / 2 * v2), v4 = v + h * k3, k4 = f(u + h * v3); u += h / 6 * (v + 2 * v2 + 2 * v3 + v4); v += h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); a += h; if (u <= 0) end = a - h * u / (u - u0); } }
    d[N * W + i] = end || 40;
  }
  const x = new THREE.DataTexture(d, W, N + 1, THREE.RedFormat, THREE.FloatType); x.needsUpdate = true; return x;
}
export async function makeHole(S, light) {
  const [gas, deep] = await Promise.all([tex('tex/gas.avif'), tex('tex/deep.avif', { srgb: true })]); gas.wrapT = deep.wrapT = THREE.ClampToEdgeWrapping; gas.anisotropy = deep.anisotropy = 1;
  const G = new THREE.Matrix3().setFromMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(.62, 2.35, -.50))), u = { C: S.C, P: S.P, gas: { value: gas }, deep: { value: deep }, path: { value: paths() }, uT: U.time, unit: { value: 110 }, px: { value: .0005 }, G: { value: G }, beam: { value: 1.55 }, gain: { value: 2.5 } };
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, defines: { M: light ? 2 : 4, TURNS: light ? 2 : 3 },
    vertexShader: `varying vec3 vD; void main(){ vD = transpose( mat3( viewMatrix ) ) * vec3( ( position.x + projectionMatrix[ 2 ][ 0 ] ) / projectionMatrix[ 0 ][ 0 ], ( position.y + projectionMatrix[ 2 ][ 1 ] ) / projectionMatrix[ 1 ][ 1 ], - 1. ); gl_Position = vec4( position.xy, 0., 1. ); }`,
    fragmentShader: `varying vec3 vD; uniform vec3 C, P; uniform float unit, uT, px, beam, gain; uniform sampler2D gas, deep, path; uniform mat3 G; const float PI = 3.14159265, LENS = ${LENS.toFixed(3)}, BC = ${BC.toFixed(7)};
      // the four colours of the sheet: 2,000 K, 3,500 K, 6,500 K, 12,000 K
      vec3 heat( float T ){ float l = log2( max( T, 300. ) ); vec3 x = mix( vec3( .761, .070, .017 ), vec3( 1., .429, .087 ), clamp( ( l - 10.966 ) / .807, 0., 1. ) ); x = mix( x, vec3( 1., .880, .558 ), clamp( ( l - 11.773 ) / .893, 0., 1. ) ); x = mix( x, vec3( .672, .807, 1. ), clamp( ( l - 12.666 ) / .885, 0., 1. ) ); float k = min( T / 2000., 1. ); return x * k * k; }
      float erf1( float x ){ float y = x * x; return sign( x ) * sqrt( max( 1. - exp( - y * ( 1.2732395 + .147 * y ) / ( 1. + .147 * y ) ), 0. ) ); }
      float column( float b ){ float d = b - BC, t = log( 1. + abs( d ) * ${(1 / EPS).toFixed(1)} ); return d >= 0. ? 512. + 511. * min( t / ${LP.toFixed(6)}, 1. ) : 511. - 511. * min( t / ${LM.toFixed(6)}, 1. ); }
      float at( float x, float y ){ ivec2 p = ivec2( min( floor( x ), x < 512. ? 510. : 1022. ), floor( y ) ); vec2 f = vec2( x, y ) - vec2( p ); return mix( mix( texelFetch( path, p, 0 ).r, texelFetch( path, p + ivec2( 1, 0 ), 0 ).r, f.x ), mix( texelFetch( path, p + ivec2( 0, 1 ), 0 ).r, texelFetch( path, p + ivec2( 1, 1 ), 0 ).r, f.x ), f.y ); }
      float near( float x, float a ){ return at( x, clamp( a * ${((N - 1) / PSI).toFixed(6)}, 0., 510.999 ) ); }   // 1 / distance after an angle a
      // gas on its orbit: the inside overtakes the outside. Two copies take turns, so the threads never wind up too far
      vec3 gasAt( float r, float a, float lod ){ float y = log( r / 2.4 ) / 1.79, w = .50 * pow( 3. / r, 1.5 ), Q = 26., p = fract( uT / Q ), q = fract( uT / Q + .5 ), k = abs( 2. * p - 1. ); vec3 A = textureLod( gas, vec2( ( a - w * ( p * Q + 9. ) ) / 6.2831853, y ), lod ).rgb, B = textureLod( gas, vec2( ( a - w * ( q * Q + 9. ) ) / 6.2831853 + .37, y ), lod ).rgb; return ( mix( A, B, k ) - .5 ) / sqrt( k * k + ( 1. - k ) * ( 1. - k ) ) + .5; }
      vec4 h4( vec2 p ){ vec4 q = fract( p.xyxy * vec4( .1031, .1030, .0973, .1099 ) ); q += dot( q, q.wzxy + 33.33 ); return fract( ( q.xxyz + q.yzzw ) * q.zywx ); }
      // a star keeps its light: where the sky is squeezed together it fades instead of turning into grain
      vec3 stars( vec3 d, float w, float milk ){ vec3 a = abs( d ), c = vec3( 0. ); vec2 uv; float f; if ( a.x > a.y && a.x > a.z ) { uv = d.yz / d.x; f = d.x > 0. ? 0. : 1.; } else if ( a.y > a.z ) { uv = d.xz / d.y; f = d.y > 0. ? 2. : 3.; } else { uv = d.xy / d.z; f = d.z > 0. ? 4. : 5.; }
        float s0 = px * .62; for ( int l = 0; l < 4; l ++ ) { float S = l == 0 ? 15. : l == 1 ? 46. : l == 2 ? 120. : 300.; vec2 q = ( uv + 1. ) * S + f * 311. + float( l ) * 57., id = floor( q ); vec4 h = h4( id ); float keep = l == 0 ? .34 : l == 1 ? .34 + .4 * milk : l == 2 ? .30 + .7 * milk : .10 + .9 * milk; if ( h.w > keep ) continue; vec2 o = ( q - id - .22 - .56 * h.xy ) / S; float m = pow( h.w / keep, 5. ), big = l == 0 ? 1. + m : 1., r = max( .00036 * big / LENS, w * .62 * big ); c += mix( mix( vec3( 1., .62, .36 ), vec3( 1., .93, .84 ), smoothstep( .0, .45, h.z ) ), vec3( .62, .76, 1. ), smoothstep( .55, 1., h.z ) ) * exp( - dot( o, o ) / ( r * r ) ) * min( s0 * s0 * big * big / ( r * r ), 1. ) * ( l == 0 ? .45 + 3.2 * m : l == 1 ? .20 + .7 * m : l == 2 ? ( .10 + .34 * m ) * ( .7 + 1.2 * milk ) : ( .09 + .26 * m ) * milk * 1.6 ); } return c; }
      vec3 beyond( vec3 d, float w ){ vec3 e = G * d; vec3 c = textureLod( deep, vec2( atan( e.z, e.x ) / 6.2831853 + .5, asin( clamp( e.y, - 1., 1. ) ) / PI + .5 ), clamp( log2( w * 651.9 ), 0., 8. ) ).rgb; return c * vec3( .044, .042, .046 ) + stars( d, w, clamp( dot( c, vec3( .6 ) ), 0., 1. ) ); }   // more stars where the band of the galaxy runs
      void main(){
        vec3 ro = ( cameraPosition - C ) / unit, see = normalize( vD ); float R = max( length( ro ), 24. ); vec3 e1 = normalize( ro ); float ct = - dot( see, e1 ); vec3 q = see + ct * e1; float qs = max( length( q ), 1e-5 ), an = atan( qs, ct ); an *= mix( 1. / LENS, 1., smoothstep( .62, PI, an ) ); vec3 e2 = q / qs;
        // the ray runs in the plane of e1 (from the hole to us) and e2. a0: angle it has already travelled when it is here, last: angle at which it leaves for the stars
        float s = max( sin( an ), 2e-5 ), ca = cos( an ), b = R * s / sqrt( 1. - s * s / R ), x = column( b ), a0 = an + .5 * ( 1. - ca ) * ( 1. - ca ) * ( 2. + ca ) / ( R * s ), last;
        bool away = an > 1.6, caught = ! away && b < BC; if ( away ) last = PI - an + .5 * ( 1. + ca ) * ( 1. + ca ) * ( 2. - ca ) / ( R * s ); else last = PI + 2. / b + 2.945243 / ( b * b ) + 5.3333 / ( b * b * b ) - a0;
        if ( ! away && b < ${BMAX.toFixed(1)} ) { ivec2 p = ivec2( min( floor( x ), x < 512. ? 510. : 1022. ), 512 ); last = mix( texelFetch( path, p, 0 ).r, texelFetch( path, p + ivec2( 1, 0 ), 0 ).r, x - float( p.x ) ) - a0; }
        // where it crosses the plane of the disc, and where it passes the axis
        float A1 = dot( e1, P ), A2 = dot( e2, P ), Si = max( length( vec2( A1, A2 ) ), 1e-3 ), fd = atan( A1, - A2 ), fp = atan( A2, A1 ); if ( fd < 0. ) fd += PI; if ( fp < 0. ) fp += PI;
        vec3 fk = fd + vec3( 0., PI, 2. * PI ), uk = vec3( near( x, a0 + fk.x ), near( x, a0 + fk.y ), near( x, a0 + fk.z ) ), lk = log( max( uk, .02 ) ), wk = abs( dFdx( lk ) ) + abs( dFdy( lk ) ), col = vec3( 0. );
        vec3 t1 = normalize( cross( P, vec3( .31, .22, .93 ) ) ), t2 = cross( P, t1 ); float X1 = dot( e1, t1 ), X2 = dot( e2, t1 ), Y1 = dot( e1, t2 ), Y2 = dot( e2, t2 ), Lz = - b * dot( cross( e1, e2 ), P ), tr = 1., til = caught ? 99. : last; bool first = fd < fp;
        if ( ! away && b < 15.5 ) for ( int j = 0; j < TURNS * 2; j ++ ) { int k = j / 2; bool even = j % 2 == 0; float a = ( even ? min( fd, fp ) : max( fd, fp ) ) + float( k ) * PI; if ( a > til || tr < .004 ) break;
          if ( even == first ) {    // ---- the disc: thin and sharp inside, thicker and softer outside. A ray that grazes it stays inside for a long way, so it is looked at in M pieces
            float r0 = 1. / uk[ k ], lod = log2( wk[ k ] / .00175 + 1e-3 ) - .7, seen = min( 1., .45 / max( wk[ k ], 1e-3 ) ); /* thinner than a pixel: fainter, not dotted */ if ( r0 < 2.2 || r0 > 16. ) continue;
            float D = asin( min( 2.3 * ( .014 + .0040 * r0 ) / Si, 1. ) ), e0 = - 1e9; for ( int m = 0; m < M; m ++ ) { float d2 = D * ( 2. * float( m + 1 ) / float( M ) - 1. ), dc = d2 - D / float( M ), f = a + dc, u = near( x, a0 + f ), r = 1. / u; if ( r < 2.4 || r > 14.6 ) { e0 = - 1e9; continue; }
              float th = .014 + .0040 * r, w1 = e0 > - 1e8 ? e0 : erf1( Si * sin( d2 - 2. * D / float( M ) ) / th ), w2 = erf1( Si * sin( d2 ) / th ), len = ( w2 - w1 ) * .8862 * th / Si * r * sqrt( 1. / ( b * b * u * u ) + u ), cf = cos( f ), sf = sin( f ), az = atan( Y1 * cf + Y2 * sf, X1 * cf + X2 * sf ); e0 = w2;
              vec3 g = gasAt( r, az, clamp( lod + smoothstep( 6., 12., r ) * 1.6, 0., 7. ) ); float p = mix( clamp( g.r * .50 + g.g * .62 - .06, 0., 1.4 ), .50, .62 * smoothstep( 5.5, 11., r ) ), edge = r + ( g.r - .5 ) * 2.4 + ( g.b - .4 ) * 1.5;
              float dens = smoothstep( 2.72, 3.18, r + ( g.g - .5 ) * .10 ) * pow( 1. - smoothstep( 4.4, 13.6, edge ), 1.7 ) * ( .07 + 1.6 * p * p ), al = seen * ( 1. - exp( - dens * len * 9. * pow( 3. / r, .7 ) ) );
              float gr = sqrt( 1. - 1.5 / r ) / max( 1. - Lz * sqrt( .5 / ( r * r * r ) ), .12 ), T = 8600. * pow( 3. / r, 1.05 ) * gr * ( .84 + .34 * p );   // moving towards us: bluer and brighter; climbing out: redder
              col += tr * al * heat( T ) * gain * pow( 3. / r, 1.25 ) * pow( gr * 1.22, beam ) * ( .16 + 1.5 * p * p + .4 * g.b * g.b ); tr *= 1. - al; }
          } else if ( Si > .93 ) {   // ---- two faint jets along the axis
            float z0 = Si / max( near( x, a0 + a ), .008 ), w = ( .045 / z0 + .058 ) * 2.4; if ( z0 < .8 || acos( min( Si, 1. ) ) > w ) continue;
            for ( int m = 0; m < 6; m ++ ) { float f = a + w * ( ( float( m ) + .5 ) / 3. - 1. ), u = max( near( x, a0 + f ), .008 ), r = 1. / u, cf = cos( f ), sf = sin( f ), sm = A1 * cf + A2 * sf, z = r * abs( sm ), rho = r * sqrt( max( 1. - sm * sm, 0. ) ), wj = .045 + .058 * z, am = atan( Y1 * cf + Y2 * sf, X1 * cf + X2 * sf ), n = textureLod( gas, vec2( .034 * z - uT * .02 + .5 * step( sm, 0. ), .30 + .045 * rho * cos( am - 1.1 ) / wj ), 1. ).r;
              col += tr * vec3( .50, .52, 1. ) * exp( - rho * rho / ( wj * wj ) ) * smoothstep( .9, 3.4, z ) * exp( - z * .085 ) * w / 3. * r * sqrt( 1. / ( b * b * u * u ) + u ) * .030 * ( .10 + 2.4 * n * n ) / ( .08 + wj ); }
          } }
        vec3 dir = e1 * cos( last ) + e2 * sin( last ), fw = fwidth( dir ); if ( ! caught ) col += tr * beyond( dir, max( px / LENS, length( fw ) * .6 ) ); gl_FragColor = vec4( min( col, 60. ), 1. ); }` });
  const mesh = new THREE.Mesh(tri, m); mesh.frustumCulled = false; mesh.renderOrder = -10; mesh.visible = false; return mesh;
}
