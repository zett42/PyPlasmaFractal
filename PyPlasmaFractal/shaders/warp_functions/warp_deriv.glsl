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
