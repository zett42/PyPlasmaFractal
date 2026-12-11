//  Value Noise 3D
//  Computes two noise values for different Z planes
//  Return value range of 0.0->1.0

#include "noise_functions/value_3d_std.glsl"

vec2 value_3d_double(vec3 P, float P2z, float variance) {
    return vec2(
        value_3d_std(P, variance),
        value_3d_std(P + vec3(0.0, 0.0, P2z), variance)
    );
}
