#include "common/math_constants.glsl"
#include "common/transforms.glsl"

vec2 warp_cellular_scale(vec2 tex_pos, vec4 noise_with_deriv, vec4 noise_color, float time, float cellular_scale) {
    
    float noise = noise_with_deriv.x;
    vec2 deriv = noise_with_deriv.yz;
    
    vec2 to_center = -normalize(deriv) * noise;

    vec2 center = tex_pos + to_center;

    // Return texture coordinates that are scaled by cellular_scale, centered at center
    vec2 new_tex_pos = (tex_pos - center) * cellular_scale + center;

    return new_tex_pos - tex_pos;
}
