// da sea
//
// Gerstner waves, which is how you draw water that rolls instead of water that only goes up and down
// each wave pushes da surface sideways as well as up, so da crests come to a point and da troughs go wide and flat,
// which is what da North Atlantic actually does
//
// da normals are worked out exactly from da same sums, not guessed from neighbours, so da light sits right on every crest
// da colour is deep water below, da sky reflected more and more as you look along da surface (Fresnel),
// a glitter where da sun lands, and fog out at da horizon
//
// written for Three.js ShaderMaterial on WebGL2

// ---------------------------------------------------------------- vertex
#ifdef VERTEX

uniform float uTime;
uniform float uWind;          // 0 calm to 1 a proper gale, scales every wave
varying vec3 vWorld;
varying vec3 vNormal;
varying float vCrest;

// one wave: direction on da water, steepness (0 flat to 1 breaking), wavelength in meters
vec3 gerstner(vec4 w, vec3 p, inout vec3 tangent, inout vec3 binormal) {
    float k = 6.28318530718 / w.w;
    float c = sqrt(9.81 / k);                       // deep water: long waves travel faster
    vec2 d = normalize(w.xy);
    float f = k * (dot(d, p.xz) - c * uTime);
    float a = w.z / k;                              // steepness over k keeps a wave from folding through itself
    tangent  += vec3(-d.x * d.x * w.z * sin(f), d.x * w.z * cos(f), -d.x * d.y * w.z * sin(f));
    binormal += vec3(-d.x * d.y * w.z * sin(f), d.y * w.z * cos(f), -d.y * d.y * w.z * sin(f));
    return vec3(d.x * a * cos(f), a * sin(f), d.y * a * cos(f));
}

void main() {
    vec3 p = (modelMatrix * vec4(position, 1.0)).xyz;
    vec3 tangent = vec3(1.0, 0.0, 0.0);
    vec3 binormal = vec3(0.0, 0.0, 1.0);
    float s = 0.35 + 0.65 * uWind;
    vec3 q = p;
    q += gerstner(vec4( 1.0,  0.35, 0.22 * s, 26.0), p, tangent, binormal);   // da long swell from da open sea
    q += gerstner(vec4( 0.6, -0.80, 0.16 * s, 13.0), p, tangent, binormal);   // a second set crossing it
    q += gerstner(vec4(-0.3,  1.00, 0.11 * s,  6.5), p, tangent, binormal);   // chop
    q += gerstner(vec4( 0.9,  0.90, 0.07 * s,  3.1), p, tangent, binormal);   // da small stuff on top
    vWorld = q;
    vNormal = normalize(cross(binormal, tangent));
    vCrest = q.y - p.y;
    gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.0);
}

#endif

// ---------------------------------------------------------------- fragment
#ifdef FRAGMENT

uniform vec3 uSunDir;         // toward da sun, normalised
uniform vec3 uSunColor;
uniform vec3 uSkyHorizon;     // da sky where it meets da sea
uniform vec3 uSkyZenith;      // da sky overhead
uniform vec3 uDeep;           // da water looking straight down
uniform vec3 uShallow;        // da water over sand, by da seawall
uniform float uFogFar;        // how far out da horizon fog is complete
varying vec3 vWorld;
varying vec3 vNormal;
varying float vCrest;

void main() {
    vec3 n = normalize(vNormal);
    vec3 v = normalize(cameraPosition - vWorld);
    float nv = max(dot(n, v), 0.0);

    // Fresnel: looking straight down you see into da water, looking along it you see da sky
    float fres = 0.02 + 0.98 * pow(1.0 - nv, 5.0);
    vec3 r = reflect(-v, n);
    vec3 sky = mix(uSkyHorizon, uSkyZenith, pow(max(r.y, 0.0), 0.6));
    vec3 water = mix(uDeep, uShallow, smoothstep(-0.2, 0.9, vCrest));
    vec3 col = mix(water, sky, fres);

    // da glitter path under da sun
    vec3 h = normalize(uSunDir + v);
    float spec = pow(max(dot(n, h), 0.0), 240.0);
    col += uSunColor * spec * 1.6;

    // foam on da sharpest crests
    float foam = smoothstep(0.55, 0.95, vCrest) * (1.0 - nv * 0.5);
    col = mix(col, vec3(0.93, 0.96, 0.97), foam * 0.6);

    // fog out toward da horizon, so da far islands sit in da distance
    float dist = length(cameraPosition - vWorld);
    float fog = 1.0 - exp(-pow(dist / uFogFar, 2.0) * 3.0);
    col = mix(col, uSkyHorizon, clamp(fog, 0.0, 1.0));

    // nothing leaves here that is not a real number (see frame_sanitize.glsl for da reason)
    gl_FragColor = vec4(max(col, vec3(0.0)), 1.0);
}

#endif
