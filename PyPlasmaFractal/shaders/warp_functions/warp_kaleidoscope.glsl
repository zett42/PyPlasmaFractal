//----------------------------------------------------------------------------------------------------------------------------------
// Warp functions for texture coordinates, based on a noise vector.
//----------------------------------------------------------------------------------------------------------------------------------

#include "common/math_constants.glsl"
#include "common/transforms.glsl"
#include "common/color_adjustment.glsl"

/// Warps texture coordinates using a kaleidoscope-like effect based on noise patterns.
///
/// This function creates a kaleidoscopic warping effect by using noise values and their derivatives
/// to distort texture coordinates. The effect can be controlled through various parameters to adjust
/// the strength, sharpness, and rotational aspects of the transformation.
///
/// @param tex_pos Original texture coordinates to be warped.
/// @param noise_with_deriv A vec4 containing noise value (x) and its derivatives (yz).
/// @param noise_color A vec4 containing the current noise color.
/// @param time Current time value for animation effects.
/// @param strength Controls the intensity of the warping effect.
/// @param sharpness Adjusts how sharply the effect transitions between cells.
/// @param distortion Amount of additional distortion applied to the derivatives.
/// @param rotation Rotation angle applied to the derivative vectors.
/// @param noise_rotation Controls how much the noise value influences the rotation.
/// @param border_fade Controls the fade effect towards the border.
/// @param border_size Defines where the border fade starts.
/// @param center_scale Controls the noise-based scaling from center.
/// @return vec2 Offset vector to be applied to the original texture coordinates.

vec2 warp_kaleidoscope(vec2 tex_pos, vec4 noise_with_deriv, vec4 noise_color, float time, 
                       float strength, float sharpness, float distortion, float rotation, 
                       float noise_rotation, float border_size, float border_fade) {
    
    float noise = noise_with_deriv.x;
    vec2 derivative_xy = noise_with_deriv.yz;
    float derivative_z = noise_with_deriv.w;
 
    // Compress derivative using tanh to smooth transitions and prevent rotation flipping
    // The scale factor (2.0) controls compression strength: higher = more compression
    float compressed_deriv_z = tanh(derivative_z * 2.0);
 
    // Create and apply rotation matrix with noise influence

    float total_rotation = (rotation + noise_rotation * noise * M_PI * 2.0) * compressed_deriv_z;

    mat2 rot = mat2(cos(total_rotation), -sin(total_rotation),
                    sin(total_rotation), cos(total_rotation));
    derivative_xy = rot * derivative_xy;
      
    // Create a distortion that varies by noise value
    vec2 distorted_derivative_xy = derivative_xy * (1.0 + distortion * noise);
    
    // Calculate how the noise influence should scale the offset
    float cell_influence = 1.0 - pow(noise, sharpness);

    // Calculate offset that pulls texture coordinates towards cell centers
    vec2 offset = strength * distorted_derivative_xy * cell_influence; 
    
    // Apply border effect: no offset in border area, smooth transition to full offset
    float dist_from_center = length(tex_pos - 0.5);
    float border_radius = 1.0 - border_size;
    float transition_start = border_radius - border_fade;
    float border_factor = smoothstep(border_radius, transition_start, dist_from_center);
    
    return offset * border_factor;
}
