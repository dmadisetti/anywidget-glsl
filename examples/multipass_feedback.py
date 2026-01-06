"""
Multi-Pass Rendering and Feedback Buffers

Demonstrates composing shaders with multiple passes and using backbuffers for feedback effects.
Run with: marimo edit multipass_feedback.py
"""

import marimo

__generated_with = "0.17.2"
app = marimo.App()


@app.cell(hide_code=True)
def _():
    import marimo as mo

    from anywidget_glsl import ToyGLSL

    return ToyGLSL, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    # Multi-Pass Rendering & Feedback

    Learn how to compose complex effects using multiple shader passes and feedback buffers.
    """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    ## Example 1: Simple Multi-Pass Blur

    First pass creates content, second pass blurs it.
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class ContentPass(ToyGLSL):
        """Generate some content to blur."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;

            // Moving circles
            vec2 pos1 = vec2(sin(iTime), cos(iTime)) * 0.3;
            vec2 pos2 = vec2(cos(iTime * 0.7), sin(iTime * 1.3)) * 0.4;

            float dist1 = length(uv - pos1);
            float dist2 = length(uv - pos2);

            float circle1 = smoothstep(0.15, 0.1, dist1);
            float circle2 = smoothstep(0.2, 0.15, dist2);

            vec3 color = vec3(1.0, 0.3, 0.5) * circle1 + vec3(0.3, 0.7, 1.0) * circle2;

            fragColor = vec4(color, 1.0);
        }
        """

    class BlurPass(ToyGLSL):
        """Simple box blur."""

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;

            // Box blur kernel
            vec4 sum = vec4(0.0);
            int samples = 5;
            float offset = 2.0;

            for (int x = -samples; x <= samples; x++) {
                for (int y = -samples; y <= samples; y++) {
                    vec2 sampleUV = uv + vec2(x, y) * offset / iResolution.xy;
                    sum += texture(iPrevPass, sampleUV);
                }
            }

            int totalSamples = (samples * 2 + 1) * (samples * 2 + 1);
            fragColor = sum / float(totalSamples);
        }
        """

    class BlurredWidget(ToyGLSL):
        """Compose the passes."""

        time = True
        _buffers = (ContentPass, BlurPass)

    BlurredWidget()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    ## Example 2: Trail Effect with Backbuffer

    Use `backbuffer=True` to access the previous frame.
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class TrailEffect(ToyGLSL):
        """Create persistent trails using backbuffer."""

        time = True
        mouse = True
        backbuffer = True  # Access previous frame via iBackbuffer

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec2 mouse = iMouse.xy / iResolution.xy;

            // Read previous frame
            vec4 prev = texture(iBackbuffer, uv);

            // Fade previous frame
            vec3 color = prev.rgb * 0.95;

            // Add new content near mouse
            float dist = length(uv - mouse);
            vec3 add = vec3(
                0.5 + 0.5 * sin(iTime * 2.0),
                0.5 + 0.5 * cos(iTime * 3.0),
                0.5 + 0.5 * sin(iTime * 5.0)
            ) * smoothstep(0.1, 0.0, dist);

            color += add;

            fragColor = vec4(color, 1.0);
        }
        """

    TrailEffect()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    ## Example 3: Feedback Loop

    Feedback creates complex emergent patterns.
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class FeedbackLoop(ToyGLSL):
        """Complex patterns from feedback."""

        time = True
        mouse = True
        backbuffer = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec2 mouse = iMouse.xy / iResolution.xy;

            // Create distortion based on previous frame
            vec2 sampleUV = uv;

            // Read previous frame at distorted coordinates
            vec4 prev = texture(iBackbuffer, sampleUV);

            // Apply rotation and zoom
            vec2 centered = sampleUV - 0.5;
            float angle = 0.01 * sin(iTime * 0.5);
            float c = cos(angle);
            float s = sin(angle);
            centered = mat2(c, -s, s, c) * centered;
            centered *= 0.998;  // Slight zoom
            sampleUV = centered + 0.5;

            // Sample with distortion
            prev = texture(iBackbuffer, sampleUV);

            // Add energy near mouse
            float dist = length(uv - mouse);
            vec3 energy = vec3(1.0, 0.8, 0.3) * smoothstep(0.05, 0.0, dist);

            // Combine and slightly fade
            vec3 color = prev.rgb * 0.99 + energy;

            // Color shift
            color = 0.98 * color + 0.02 * cos(color + iTime * 0.5 + vec3(0, 2, 4));

            fragColor = vec4(color, 1.0);
        }
        """

    FeedbackLoop()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    ## Example 4: Three-Pass Composition

    Content → Post-process → Final composite.
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class ScenePass(ToyGLSL):
        """Generate scene content."""

        time = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;

            // Animated grid
            vec2 grid = fract(uv * 8.0 + iTime * 0.5);
            float pattern = step(0.5, grid.x) * step(0.5, grid.y);

            // Color based on position
            vec3 color = vec3(uv.x, uv.y, 1.0) * pattern;

            fragColor = vec4(color, 1.0);
        }
        """

    class EdgeDetectPass(ToyGLSL):
        """Detect edges using Sobel filter."""

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec2 texelSize = 1.0 / iResolution.xy;

            // Sobel kernel for edge detection
            float gx = 0.0;
            float gy = 0.0;

            for (int y = -1; y <= 1; y++) {
                for (int x = -1; x <= 1; x++) {
                    vec2 offset = vec2(x, y) * texelSize;
                    float value = texture(iPrevPass, uv + offset).r;

                    // Sobel X
                    gx += value * float(x);
                    // Sobel Y
                    gy += value * float(y);
                }
            }

            float edge = sqrt(gx * gx + gy * gy);
            fragColor = vec4(vec3(edge), 1.0);
        }
        """

    class FinalComposite(ToyGLSL):
        """Composite original scene with edges."""

        time = True
        _buffers = (ScenePass, EdgeDetectPass)

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;

            // Get edge data from previous pass
            float edge = texture(iPrevPass, uv).r;

            // Overlay edges with animated color
            vec3 edgeColor = vec3(
                0.5 + 0.5 * sin(iTime),
                0.5 + 0.5 * cos(iTime * 1.3),
                1.0
            ) * edge;

            fragColor = vec4(edgeColor, 1.0);
        }
        """

    FinalComposite()
    return


@app.cell
def _(mo):
    mo.md(
        r"""
    ## Example 5: Reaction-Diffusion Simulation

    Classic Gray-Scott reaction-diffusion using feedback.
    """
    )
    return


@app.cell
def _(ToyGLSL):
    class ReactionDiffusion(ToyGLSL):
        """Gray-Scott reaction-diffusion."""

        time = True
        mouse = True
        backbuffer = True

        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            vec2 uv = fragCoord / iResolution.xy;
            vec2 texel = 1.0 / iResolution.xy;

            // Parameters
            float diffA = 1.0;
            float diffB = 0.5;
            float feed = 0.055;
            float kill = 0.062;
            float dt = 1.0;

            // Read current state (r=A, g=B)
            vec4 state = texture(iBackbuffer, uv);
            float A = state.r;
            float B = state.g;

            // Laplacian (simple discrete approximation)
            vec2 lap = vec2(0.0);
            lap += texture(iBackbuffer, uv + vec2(texel.x, 0.0)).rg;
            lap += texture(iBackbuffer, uv + vec2(-texel.x, 0.0)).rg;
            lap += texture(iBackbuffer, uv + vec2(0.0, texel.y)).rg;
            lap += texture(iBackbuffer, uv + vec2(0.0, -texel.y)).rg;
            lap += texture(iBackbuffer, uv + vec2(texel.x, texel.y)).rg * 0.5;
            lap += texture(iBackbuffer, uv + vec2(-texel.x, texel.y)).rg * 0.5;
            lap += texture(iBackbuffer, uv + vec2(texel.x, -texel.y)).rg * 0.5;
            lap += texture(iBackbuffer, uv + vec2(-texel.x, -texel.y)).rg * 0.5;
            lap = lap / 6.0 - vec2(A, B);

            // Reaction-diffusion equations
            float reaction = A * B * B;
            float dA = diffA * lap.x - reaction + feed * (1.0 - A);
            float dB = diffB * lap.y + reaction - (kill + feed) * B;

            A += dA * dt;
            B += dB * dt;

            // Add B near mouse
            vec2 mouse = iMouse.xy / iResolution.xy;
            float dist = length(uv - mouse);
            B += smoothstep(0.03, 0.0, dist) * 0.5;

            // Initialize if needed
            if (iTime < 0.1) {
                A = 1.0;
                B = step(0.5, fract(sin(dot(uv, vec2(12.9898, 78.233))) * 43758.5453));
            }

            // Visualize B component
            vec3 color = vec3(B);

            fragColor = vec4(A, B, 0.0, 1.0);
        }
        """

    ReactionDiffusion()
    return


if __name__ == "__main__":
    app.run()
