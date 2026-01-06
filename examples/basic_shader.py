"""
Basic Shader Examples

This example demonstrates simple animated shaders using the ToyGLSL API.
Run with: marimo edit basic_shader.py
"""

import marimo

__generated_with = "0.17.2"
app = marimo.App()

with app.setup(hide_code=True):
    import marimo as mo

    from anywidget_glsl import ToyGLSL


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    # Basic GLSL Shader Examples

    Simple animated shaders to get you started with anywidget-glsl.
    """
    )
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 1: Rainbow Gradient

    A simple animated rainbow gradient using cosine color palettes.
    """
    )
    return


@app.cell
def _():
    class Rainbow(ToyGLSL):
        """Animated rainbow gradient shader."""

        time = True  # Enable iTime uniform

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            // Normalize pixel coordinates (0.0 to 1.0)
            vec2 uv = fragCoord / iResolution.xy;

            // Create animated rainbow using cosine color palette
            vec3 color = 0.5 + 0.5 * cos(iTime + uv.xyx + vec3(0, 2, 4));

            fragColor = vec4(color, 1.0);
        }
        """

    Rainbow()
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 2: Pulsing Circle

    A circle that pulses with time in the center of the canvas.
    """
    )
    return


@app.cell
def _():
    class PulsingCircle(ToyGLSL):
        """Pulsing circle in the center."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            // Center coordinates
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;

            // Distance from center
            float dist = length(uv);

            // Pulsing radius
            float radius = 0.3 + 0.1 * sin(iTime * 2.0);

            // Smooth circle
            float circle = smoothstep(radius + 0.01, radius, dist);

            // Color based on time
            vec3 color = vec3(0.3, 0.6, 1.0) * circle;

            fragColor = vec4(color, 1.0);
        }
        """

    PulsingCircle()
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 3: Animated Waves

    Sine wave patterns that move across the screen.
    """
    )
    return


@app.cell
def _():
    class Waves(ToyGLSL):
        """Animated wave patterns."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;

            // Create wave patterns
            float wave1 = sin(uv.x * 10.0 + iTime);
            float wave2 = sin(uv.y * 10.0 + iTime * 0.8);

            // Combine waves
            float pattern = wave1 * wave2;

            // Color gradient
            vec3 color1 = vec3(0.1, 0.3, 0.8);
            vec3 color2 = vec3(0.8, 0.3, 0.5);
            vec3 color = mix(color1, color2, pattern * 0.5 + 0.5);

            fragColor = vec4(color, 1.0);
        }
        """

    Waves()
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 4: Tunnel Effect

    Classic tunnel effect with perspective distortion.
    """
    )
    return


@app.cell
def _():
    class Tunnel(ToyGLSL):
        """Classic tunnel effect."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            // Center and normalize
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;

            // Polar coordinates
            float dist = length(uv);
            float angle = atan(uv.y, uv.x);

            // Tunnel effect
            float u = iTime + 1.0 / dist;
            float v = angle / 3.14159;

            // Create pattern
            float pattern = sin(u * 4.0) * sin(v * 8.0);

            // Color
            vec3 color = vec3(0.5) + 0.5 * cos(pattern + vec3(0, 2, 4));

            fragColor = vec4(color, 1.0);
        }
        """

    Tunnel()
    return


if __name__ == "__main__":
    app.run()
