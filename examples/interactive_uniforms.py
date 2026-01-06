"""
Interactive Uniforms Examples

Demonstrates mouse interaction, keyboard input, and webcam integration.
Run with: marimo edit interactive_uniforms.py
"""

import marimo

__generated_with = "0.17.2"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    # Interactive Uniforms

    Examples showing how to use interactive inputs like mouse, keyboard, and webcam.
    """
    )
    return


@app.cell
def _():
    from anywidget_glsl import ToyGLSL

    return (ToyGLSL,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    ## Example 1: Mouse Following

    Move your mouse over the shader to see the effect.
    The circle follows your cursor position.
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class MouseFollower(ToyGLSL):
        """Circle that follows mouse position."""

        mouse = True  # Enable iMouse uniform (vec4: xy=position, zw=click state)
        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec2 mouse = iMouse.xy / iResolution.xy;

            // Distance from mouse
            float dist = length(uv - mouse);

            // Create a soft glow around mouse
            float glow = exp(-dist * 8.0);

            // Pulsing effect
            glow *= 0.8 + 0.2 * sin(iTime * 3.0);

            // Color based on mouse position
            vec3 color = vec3(mouse.x, mouse.y, 1.0 - mouse.x) * glow;

            fragColor = vec4(color, 1.0);
        }
        """

    MouseFollower()
    return


@app.cell
def _(mo):
    mo.md(
        r"""
    ## Example 2: Paint with Mouse

    Click and drag to paint! Left mouse button draws, right button erases.

    - `iMouse.z`: 1.0 when left mouse is down
    - `iMouse.w`: 1.0 when right mouse is down
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class MousePaint(ToyGLSL):
        """Paint with mouse using backbuffer for persistence."""

        mouse = True
        backbuffer = True  # Access previous frame for trail effect
        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec2 mouse = iMouse.xy / iResolution.xy;

            // Read previous frame
            vec4 prev = texture(iBackbuffer, uv);

            // Distance from mouse
            float dist = length(uv - mouse);

            // Brush size
            float brushSize = 0.03;

            // Draw if left mouse is down
            vec3 brush = vec3(0.0);
            if (iMouse.z > 0.5) {
                // Left click: draw with rainbow color
                float intensity = smoothstep(brushSize, 0.0, dist);
                brush = vec3(
                    0.5 + 0.5 * sin(iTime + uv.x * 10.0),
                    0.5 + 0.5 * sin(iTime + uv.y * 10.0),
                    0.5 + 0.5 * cos(iTime)
                ) * intensity;
            }

            // Erase if right mouse is down
            if (iMouse.w > 0.5) {
                float erase = smoothstep(brushSize * 1.5, 0.0, dist);
                prev.rgb *= (1.0 - erase);
            }

            // Slight fade over time
            vec3 color = prev.rgb * 0.998 + brush;

            fragColor = vec4(color, 1.0);
        }
        """

    MousePaint()
    return


@app.cell
def _(mo):
    mo.md(
        r"""
    ## Example 3: Ripples

    Click anywhere to create ripples!
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class Ripples(ToyGLSL):
        """Click to create ripple effects."""

        mouse = True
        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec2 mouse = iMouse.xy / iResolution.xy;

            // Distance from mouse
            float dist = length(uv - mouse);

            // Create ripples when mouse is clicked
            float ripple = 0.0;
            if (iMouse.z > 0.5) {
                // Animated ripple
                float wave = sin(dist * 50.0 - iTime * 10.0);
                ripple = wave * exp(-dist * 5.0);
            }

            // Background gradient
            vec3 bg = vec3(0.1, 0.2, 0.4) + 0.1 * cos(uv.xyx + vec3(0, 2, 4));

            // Add ripple to background
            vec3 color = bg + vec3(ripple * 0.5);

            fragColor = vec4(color, 1.0);
        }
        """

    Ripples()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    ## Example 4: Webcam Effect

    **Note**: This requires webcam permissions. Click "Allow" when prompted.

    The shader mirrors and distorts your webcam feed.
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class WebcamMirror(ToyGLSL):
        """Webcam with mirror effect."""

        webcam = True  # Enable iWebcam texture (requires camera permission)
        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;

            // Mirror horizontally
            uv.x = 1.0 - uv.x;

            // Add some wave distortion
            uv.x += 0.02 * sin(uv.y * 10.0 + iTime);
            uv.y += 0.02 * cos(uv.x * 10.0 + iTime);

            // Sample webcam
            vec3 cam = texture(iWebcam, uv).rgb;

            // Apply color effect
            cam = 0.5 + 0.5 * cos(cam + iTime * 0.5 + vec3(0, 2, 4));

            fragColor = vec4(cam, 1.0);
        }
        """

    WebcamMirror()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    ## Example 5: Keyboard Visualization

    **Note**: Keyboard input requires focus on the widget.

    Press keys to see them visualized!

    The `iKeyboard` texture is 256×1 pixels:
    - X coordinate = ASCII key code / 256
    - Brightness = key state (1.0 = pressed, 0.0 = released)
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class KeyboardViz(ToyGLSL):
        """Visualize keyboard input."""

        keyboard = True  # Enable iKeyboard texture (256×1 texture of key states)
        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;

            // Sample entire keyboard texture across width
            float keyState = texture(iKeyboard, vec2(uv.x, 0.5)).r;

            // Create bars for each key
            float bar = step(1.0 - keyState * 0.8, uv.y);

            // Color based on position
            vec3 color = vec3(uv.x, 1.0 - uv.x, 0.5 + 0.5 * sin(iTime)) * bar;

            // Add grid
            float grid = step(0.98, fract(uv.x * 256.0));
            color += vec3(grid * 0.2);

            fragColor = vec4(color, 1.0);
        }
        """

    KeyboardViz()
    return


if __name__ == "__main__":
    app.run()
