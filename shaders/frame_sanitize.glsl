// da guard
//
// da island is drawn into a half-float picture first, so bright things like da lighthouse beam can be brighter than white
// and bloom properly afterwards
//
// da danger with that is one bad number, a NaN or an infinity, from one pixel of one model on one graphics driver
// bloom blurs every pixel into its neighbours, so one bad pixel becomes a white or black square that flashes across
// da whole harbor for a frame
//
// this pass sits between da drawing and da bloom and lets nothing through that is not a real, sensible number
//
//     draw da island  ->  THIS  ->  bloom  ->  tone mapping  ->  da soft shadow tint and coastal grade
//
// a full screen pass for Three.js EffectComposer (ShaderPass), WebGL2

uniform sampler2D tDiffuse;
uniform float uCeiling;       // da brightest a pixel may be going into bloom, 64.0 is plenty
varying vec2 vUv;

// a NaN is da only number that is not equal to itself, and da only one that is neither below nor at or above zero
bool bad(float x) {
    return !(x == x) || !(x < 0.0 || x >= 0.0) || abs(x) > 1.0e30;
}

void main() {
    vec4 c = texture2D(tDiffuse, vUv);
    if (bad(c.r) || bad(c.g) || bad(c.b)) {
        // borrow from da four neighbours that are sound, and if none are, go dark for one frame and not white
        vec2 px = 1.0 / vec2(textureSize(tDiffuse, 0));
        vec3 sum = vec3(0.0);
        float n = 0.0;
        for (int i = 0; i < 4; i++) {
            vec2 o = i == 0 ? vec2(px.x, 0.0) : i == 1 ? vec2(-px.x, 0.0) : i == 2 ? vec2(0.0, px.y) : vec2(0.0, -px.y);
            vec3 s = texture2D(tDiffuse, vUv + o).rgb;
            if (!(bad(s.r) || bad(s.g) || bad(s.b))) {
                sum += s;
                n += 1.0;
            }
        }
        c.rgb = n > 0.0 ? sum / n : vec3(0.0);
    }
    c.rgb = clamp(c.rgb, vec3(0.0), vec3(uCeiling));
    gl_FragColor = vec4(c.rgb, 1.0);
}

// da same care is taken everywhere a number could go wrong
//   pow(x, y)      is always pow(max(x, 0.0), y)
//   normalize(v)   is never asked of a vector of no length
//   and every model has its positions and normals checked once as it is loaded
