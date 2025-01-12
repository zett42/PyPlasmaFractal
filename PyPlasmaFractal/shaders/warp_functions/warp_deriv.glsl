//----------------------------------------------------------------------------------------------------------------------------------
// Warp functions for texture coordinates, based on a noise vector.
//----------------------------------------------------------------------------------------------------------------------------------

#include "common/math_constants.glsl"
#include "common/transforms.glsl"

/// Creates a warping effect by offsetting texture coordinates based on noise derivatives and rotation.
/// 
/// This function generates a controlled distortion of texture coordinates by combining:
/// 1. Noise derivatives that determine the direction and magnitude of the distortion
/// 2. Rotation of the derivatives for more varied distortion patterns
/// 3. A sigmoid-based isolation of noise values to create more pronounced effects
/// 4. Angle modulation based on the noise value for dynamic rotation behavior
///
/// The resulting effect can create smooth, continuous distortions in the texture space,
/// useful for creating flowing, liquid-like animations or organic distortion patterns.
///
/// @param tex_pos Input texture coordinates to be warped
/// @param noise_with_deriv Vec4 containing (noise, dNoise/dx, dNoise/dy, unused)
/// @param noise_color Current noise color value (can influence the warping behavior)
/// @param time Current animation time in seconds
/// @param amplitude Overall strength of the warping effect
/// @param isolation_factor Controls the steepness of the sigmoid function
/// @param isolation_midpoint Center point of the sigmoid function (range: 0 to 1)
/// @param angle Base rotation angle for the derivatives (in radians)
/// @param angle_modulation Intensity of noise-based angle modulation
///
/// @return vec2 Offset vector to be added to the original texture coordinates

vec2 warp_offset_deriv(vec2 tex_pos, vec4 noise_with_deriv, vec4 noise_color, float time, float amplitude, float isolation_factor, float isolation_midpoint, float angle, float angle_modulation) {
    
    float noise = noise_with_deriv.x;

    vec2 derivatives = noise_with_deriv.yz;
    
    // Modulate angle with noise. Use the sign of the noise to ensure there is rotation in both directions.
    float modulated_angle = angle * sign(noise) + (noise * angle_modulation * M_PI);
    
    // Create rotation matrix
    mat2 rotation = mat2(cos(modulated_angle), -sin(modulated_angle),
                         sin(modulated_angle), cos(modulated_angle));
    
    // Rotate the derivatives
    derivatives = rotation * derivatives * 0.02;

    // Apply sigmoid transformation to the noise
    float modified_noise = sign(noise) * sigmoid(abs(noise), isolation_factor, isolation_midpoint);

    // Calculate offset
    vec2 offset = amplitude * derivatives * modified_noise;

    return offset;    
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

vec2 warp_kaleidoscope(vec2 tex_pos, vec4 noise_with_deriv, vec4 noise_color, float time, 
                       float strength, float sharpness, float distortion, float rotation) {
    float noise = noise_with_deriv.x;
    vec2 derivatives = noise_with_deriv.yz;
    
    // Create and apply rotation matrix
    mat2 rot = mat2(cos(rotation), -sin(rotation),
                    sin(rotation), cos(rotation));
    derivatives = rot * derivatives;
    
    // The cellular noise derivatives point towards cell centers
    float cell_influence = 1.0 - pow(noise, sharpness);
    
    // Create a distortion field that varies by cell
    vec2 distorted_derivatives = derivatives * (1.0 + distortion * noise);
    
    // Calculate offset that pulls texture coordinates towards cell centers
    vec2 offset = strength * distorted_derivatives * cell_influence;
    
    return offset;
}
