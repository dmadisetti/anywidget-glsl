"""
Built-in Filters Examples

Demonstrates the built-in filter effects and how to combine them.
Run with: marimo edit filters_demo.py
"""

# ruff: noqa: B018

import marimo

__generated_with = "0.17.2"
app = marimo.App()

with app.setup(hide_code=True):
    import marimo as mo

    from anywidget_glsl import ToyGLSL
    from anywidget_glsl.filters import Blur, Trail


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    # Built-in Filters

    anywidget-glsl includes built-in filter effects that can be easily applied
    to any shader using the string-free connector system.
    """
    )
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 1: Blur Filter

    Apply Gaussian blur to animated content.
    """
    )
    return


@app.cell
def _():
    class AnimatedContent(ToyGLSL):
        """Generate some content to blur."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;

            // Moving pattern
            float pattern = sin(uv.x * 10.0 + iTime) * cos(uv.y * 10.0 + iTime);

            vec3 color = vec3(
                0.5 + 0.5 * sin(pattern + iTime),
                0.5 + 0.5 * cos(pattern + iTime * 1.3),
                0.5 + 0.5 * sin(pattern * 2.0 + iTime * 0.7)
            );

            fragColor = vec4(color, 1.0);
        }
        """

    # Apply blur filter with radius=5
    blurred = Blur[5](source=AnimatedContent.frag)
    blurred
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 2: Trail Filter

    Create motion trails with decay effect.
    """
    )
    return


@app.cell
def _():
    class MovingCircle(ToyGLSL):
        """A moving circle."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;

            // Circle position
            vec2 pos = vec2(sin(iTime), cos(iTime)) * 0.3;

            // Distance from circle
            float dist = length(uv - pos);

            // Create circle
            float circle = smoothstep(0.1, 0.08, dist);

            vec3 color = vec3(1.0, 0.5, 0.3) * circle;

            fragColor = vec4(color, 1.0);
        }
        """

    trails = Trail(source=MovingCircle.frag, decay=0.95)
    trails
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 3: Combining Filters

    Chain multiple filters together.
    """
    )
    return


@app.cell
def _():
    class ComplexContent(ToyGLSL):
        """Complex animated content."""

        time = True
        mouse = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;
            vec2 mouse = (iMouse.xy - 0.5 * iResolution.xy) / iResolution.y;

            // Distance from mouse
            float dist = length(uv - mouse);

            // Pulsing circle
            float circle = smoothstep(0.15, 0.1, dist);

            // Color based on angle
            float angle = atan(uv.y - mouse.y, uv.x - mouse.x);
            vec3 color = vec3(
                0.5 + 0.5 * sin(angle * 3.0 + iTime),
                0.5 + 0.5 * cos(angle * 5.0 + iTime * 1.5),
                0.5 + 0.5 * sin(angle * 7.0 + iTime * 2.0)
            ) * circle;

            fragColor = vec4(color, 1.0);
        }
        """

    # Chain filters: content → trail → blur
    with_trails = Trail(source=ComplexContent.frag, decay=0.92)
    # Blur uses default radius=3 when called without []
    final = Blur[3](source=with_trails.frag)
    final
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 4: Custom Decay Rate

    Adjust the trail decay to control persistence.
    """
    )
    return


@app.cell
def _():
    class Sparkles(ToyGLSL):
        """Random sparkles."""

        time = True

        _glsl = r"""
        float random(vec2 st) {
            return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
        }

        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;

            // Random sparkles
            vec2 id = floor(uv * 20.0 + iTime * 0.5);
            float sparkle = step(0.98, random(id + vec2(iTime)));

            vec3 color = vec3(1.0) * sparkle;

            fragColor = vec4(color, 1.0);
        }
        """

    # Very slow decay for long-lasting trails
    long_trails = Trail(source=Sparkles.frag, decay=0.99)
    long_trails
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 5: Blur Radius Comparison

    Different blur radii for different effects.
    """
    )
    return


@app.cell
def _():
    class SharpContent(ToyGLSL):
        """Sharp geometric content."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;

            // Rotating square
            float angle = iTime;
            float c = cos(angle);
            float s = sin(angle);
            mat2 rot = mat2(c, -s, s, c);
            uv = rot * uv;

            // Square
            float square = step(abs(uv.x), 0.2) * step(abs(uv.y), 0.2);

            vec3 color = vec3(0.3, 0.7, 1.0) * square;

            fragColor = vec4(color, 1.0);
        }
        """

    # Light blur (radius=2)
    light_blur = Blur[2](source=SharpContent.frag)

    # Heavy blur (radius=10)
    heavy_blur = Blur[10](source=SharpContent.frag)

    # Display both
    mo.hstack([light_blur, heavy_blur])
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Creating Custom Filters

    You can create your own filters using the same pattern:

    ```python
    class MyFilter(ToyGLSL):
        # Use ConnectorRef to accept source input
        source = ConnectorRef()  # Will be sampled as iPrevPass

        _glsl = r'''
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec3 color = texture(iPrevPass, uv).rgb;

            // Apply your filter effect here
            color = some_transform(color);

            fragColor = vec4(color, 1.0);
        }
        '''
    ```

    Then use it like:
    ```python
    filtered = MyFilter(source=SomeShader.frag)
    ```
    """
    )
    return


if __name__ == "__main__":
    app.run()
