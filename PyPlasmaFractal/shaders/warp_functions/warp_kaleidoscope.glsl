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
/// @return vec2 Offset vector to be applied to the original texture coordinates.

vec2 warp_kaleidoscope(vec2 tex_pos, vec4 noise_with_deriv, vec4 noise_color, float time, 
                       float strength, float sharpness, float distortion, float rotation, 
                       float noise_rotation, float border_size, float border_fade) {
    
    float noise = noise_with_deriv.x;
    vec2 derivatives = noise_with_deriv.yz;
 
    // Create and apply rotation matrix with noise influence
    float total_rotation = rotation + noise_rotation * noise * M_PI * 2.0;
    mat2 rot = mat2(cos(total_rotation), -sin(total_rotation),
                    sin(total_rotation), cos(total_rotation));
    derivatives = rot * derivatives;
    
    // The cellular noise derivatives point towards cell centers
    float cell_influence = 1.0 - pow(noise, sharpness);
    
    // Create a distortion field that varies by cell
    vec2 distorted_derivatives = derivatives * (1.0 + distortion * noise);
    
    // Calculate offset that pulls texture coordinates towards cell centers
    vec2 offset = strength * distorted_derivatives * cell_influence;
    
    // Apply border effect: no offset in border area, smooth transition to full offset
    float dist_from_center = length(tex_pos - 0.5);
    float border_radius = 1.0 - border_size;
    float transition_start = border_radius - border_fade;
    float border_factor = smoothstep(border_radius, transition_start, dist_from_center);
    
    return offset * border_factor;
}

/// Modifies texture coordinates using noise and derivatives to create fractal-like patterns in feedback effects.
///
/// This function duplicates texture elements around centers calculated from noise values and their derivatives,
/// facilitating the generation of complex, evolving patterns. These transformations are enhanced through parameters
/// controlling duplication scale, influence radius, non-linearity of transformations, and dynamic rotation effects,
/// both static and time-modulated. 
///
/// @param tex_pos Original texture coordinates.
/// @param noise_with_deriv A vec4 containing the noise value (x) and its derivatives (yz), influencing the duplication scale
///   and the dynamic centers.
/// @param noise_color A vec4 containing the current noise color.
/// @param time Current time or frame number, used to add a temporal variation to the noise calculations for error adjustments.
/// @param duplication_scale Scales duplication, affecting spatial distribution.
/// @param influence_radius Defines the focus area of the effect.
/// @param non_linearity Adjusts the progression of the influence curve.
/// @param base_rotation_intensity Base rotation intensity around dynamic centers.
/// @param time_modulation_intensity Modulates rotation intensity over time.
/// @param frequency Controls the oscillation speed of time-based rotation.
/// @return vec2 New texture coordinates after applying duplication and dynamic transformations.

vec2 warp_infinite_mirror(vec2 tex_pos, vec4 noise_with_deriv, vec4 noise_color, float time, float duplication_scale, float influence_radius, float non_linearity, float base_rotation_intensity, float time_modulation_intensity, float frequency) {
    
    duplication_scale = duplication_scale * 4.0; // Scaled duplication scale
    non_linearity = non_linearity * 10.0; // Scaled non-linearity
    base_rotation_intensity = base_rotation_intensity * 2.0; // Base intensity of the rotation
    frequency = frequency * 10.0; // Scaled frequency of the time-based modulation

    float noise_value = noise_with_deriv.x;
    vec2 derivatives = noise_with_deriv.yz;

    vec2 center = tex_pos + duplication_scale * noise_value * normalize(derivatives);
    vec2 displacement = tex_pos - center;

    // Calculate normalized distance and influence
    float normalized_distance = length(displacement) / influence_radius;
    float falloff_power = mix(0.1, 2.0, non_linearity);
    float influence = 1.0 - pow(clamp(normalized_distance, 0.0, 1.0), falloff_power);

    // Calculate rotation with time modulation
    float time_modulation = sin(time * frequency) * time_modulation_intensity * M_PI * 2;
    float rotation_angle = time_modulation + base_rotation_intensity;
    mat2 rotation_matrix = mat2(cos(rotation_angle), -sin(rotation_angle),
                               sin(rotation_angle), cos(rotation_angle));

    // Apply rotation around the center
    vec2 rotated_pos = center + rotation_matrix * (tex_pos - center);

    // Calculate new texture coordinates
    vec2 new_pos = mix(tex_pos, 2.0 * rotated_pos - center, influence);

    return new_pos - tex_pos;   
}
