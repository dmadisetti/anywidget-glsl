"""
Pipeline API Examples

Demonstrates the vertex + fragment pipeline API for advanced use cases.
Run with: marimo edit pipeline_demo.py
"""

# ruff: noqa: B018

import marimo

__generated_with = "0.17.2"
app = marimo.App()

with app.setup:
    import marimo as mo
    import numpy as np

    from anywidget_glsl import uniform
    from anywidget_glsl.pipeline import (
        Color,
        FragmentProgram,
        In,
        Out,
        PipelineFactory,
        VertexProgram,
    )


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    # Pipeline API Examples

    The Pipeline API gives you full control over both vertex and fragment shaders,
    enabling advanced rendering techniques beyond the ToyGLSL image shader API.
    """
    )
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 1: Colored Triangle

    Basic pipeline with position and color vertex attributes.
    """
    )
    return


@app.cell
def _():
    class TriangleVert(VertexProgram):
        """Vertex shader for colored triangle."""

        primitive = "triangles"

        # Input attributes from Python
        position = In[uniform.Vec2](loc=0).tag(sync=True)
        color = In[uniform.Vec3](loc=1).tag(sync=True)

        # Varyings passed to fragment shader
        v_color = Out[uniform.Vec3]()
        gl_Position = Out[uniform.Vec4]()

        _glsl = """
        void main() {
            v_color = color;
            gl_Position = vec4(position, 0.0, 1.0);
        }
        """

    class TriangleFrag(FragmentProgram):
        """Fragment shader for colored triangle."""

        # Receive varying from vertex shader
        v_color = TriangleVert.v_color

        # Output color
        color0 = Color[uniform.Vec4](loc=0)

        _glsl = """
        void main() {
            color0 = vec4(v_color, 1.0);
        }
        """

    # Create pipeline widget
    TrianglePipeline = PipelineFactory(TriangleFrag.color0)

    # Define geometry
    positions = np.array([[-0.5, -0.5], [0.5, -0.5], [0.0, 0.5]], dtype=np.float32)

    colors = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    # Create and display widget
    triangle = TrianglePipeline(position=positions, color=colors)
    triangle  # Blank
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 2: Animated Points

    Use time uniform in vertex shader to animate vertices.
    """
    )
    return


@app.cell
def _():
    class AnimatedVert(VertexProgram):
        """Animated vertex positions."""

        time = True  # Enable time uniform
        primitive = "points"

        # Vertex attributes
        base_position = In[uniform.Vec2](loc=0).tag(sync=True)
        v_index = In[uniform.Float](loc=1).tag(sync=True)

        # Varyings
        v_color = Out[uniform.Vec3]()
        gl_Position = Out[uniform.Vec4]()

        _glsl = """
        void main() {
            // Animate position based on time and index
            vec2 pos = base_position;
            float angle = iTime + v_index;
            float radius = 0.3 + 0.1 * sin(iTime * 2.0 + v_index);

            pos.x += cos(angle) * radius;
            pos.y += sin(angle) * radius;

            // Color based on index
            v_color = vec3(
                0.5 + 0.5 * sin(v_index + iTime),
                0.5 + 0.5 * cos(v_index + iTime * 1.3),
                0.5 + 0.5 * sin(v_index * 2.0 + iTime * 0.7)
            );

            gl_Position = vec4(pos, 0.0, 1.0);
            gl_PointSize = 10.0;
        }
        """

    class AnimatedFrag(FragmentProgram):
        """Fragment shader for animated points."""

        v_color = AnimatedVert.v_color
        color0 = Color[uniform.Vec4](loc=0)

        _glsl = """
        void main() {
            color0 = vec4(v_color, 1.0);
        }
        """

    AnimatedPipeline = PipelineFactory(AnimatedFrag.color0)

    # Create points in a circle
    num_points = 12
    base_pos = np.zeros((num_points, 2), dtype=np.float32)  # Start at origin
    indices = np.arange(num_points, dtype=np.float32)

    # Attribute 'v_index' must have shape (N, 1), got (12,)
    animated = AnimatedPipeline(base_position=base_pos, v_index=indices)
    animated
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 3: Textured Quad

    Render a textured quad using UV coordinates.
    """
    )
    return


@app.cell
def _():
    # Uniform `iFrame` is not linkable between attached shaders.
    class QuadVert(VertexProgram):
        """Vertex shader for textured quad."""

        primitive = "triangles"

        position = In[uniform.Vec2](loc=0).tag(sync=True)
        texcoord = In[uniform.Vec2](loc=1).tag(sync=True)

        v_uv = Out[uniform.Vec2]()
        gl_Position = Out[uniform.Vec4]()

        _glsl = """
        void main() {
            v_uv = texcoord;
            gl_Position = vec4(position, 0.0, 1.0);
        }
        """

    class QuadFrag(FragmentProgram):
        """Fragment shader with procedural texture."""

        time = True
        v_uv = QuadVert.v_uv
        color0 = Color[uniform.Vec4](loc=0)

        _glsl = """
        void main() {
            // Procedural texture pattern
            vec2 uv = v_uv;

            // Checkerboard
            vec2 grid = floor(uv * 8.0);
            float checker = mod(grid.x + grid.y, 2.0);

            // Animate
            vec3 color1 = vec3(0.2, 0.4, 0.8);
            vec3 color2 = vec3(0.8, 0.3, 0.5);
            vec3 color = mix(color1, color2, checker);

            // Add time-based effect
            color *= 0.8 + 0.2 * sin(uv.x * 10.0 + iTime);

            color0 = vec4(color, 1.0);
        }
        """

    QuadPipeline = PipelineFactory(QuadFrag.color0)

    # Quad vertices (two triangles)
    quad_positions = np.array(
        [[-0.8, -0.8], [0.8, -0.8], [0.8, 0.8], [-0.8, -0.8], [0.8, 0.8], [-0.8, 0.8]],
        dtype=np.float32,
    )

    quad_uvs = np.array(
        [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]],
        dtype=np.float32,
    )

    quad = QuadPipeline(position=quad_positions, texcoord=quad_uvs)
    quad
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Example 4: Per-Vertex Transformations

    Apply transformations in the vertex shader.
    """
    )
    return


@app.cell
def _():
    # Uniform `iFrame` is not linkable between attached shaders.
    class TransformVert(VertexProgram):
        """Vertex shader with rotation and scale."""

        primitive = "triangles"
        time = True

        position = In[uniform.Vec2](loc=0).tag(sync=True)

        v_pos = Out[uniform.Vec2]()
        gl_Position = Out[uniform.Vec4]()

        _glsl = """
        void main() {
            // Rotation matrix
            float angle = iTime;
            float c = cos(angle);
            float s = sin(angle);
            mat2 rotation = mat2(c, -s, s, c);

            // Scale with time
            float scale = 0.5 + 0.3 * sin(iTime * 0.5);

            // Apply transformation
            vec2 pos = rotation * position * scale;

            v_pos = pos;
            gl_Position = vec4(pos, 0.0, 1.0);
        }
        """

    class TransformFrag(FragmentProgram):
        """Fragment shader with gradient."""

        v_pos = TransformVert.v_pos
        color0 = Color[uniform.Vec4](loc=0)

        _glsl = """
        void main() {
            // Color based on position
            vec3 color = vec3(
                0.5 + 0.5 * v_pos.x,
                0.5 + 0.5 * v_pos.y,
                1.0
            );

            color0 = vec4(color, 1.0);
        }
        """

    TransformPipeline = PipelineFactory(TransformFrag.color0)

    # Create a square
    square_positions = np.array(
        [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]],
        dtype=np.float32,
    )

    transform = TransformPipeline(position=square_positions)
    transform
    return


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    ## Summary

    The Pipeline API provides:

    - **Full vertex shader control**: Transform vertices, animate geometry
    - **Type-safe varyings**: Pass data from vertex to fragment shader
    - **Multiple attributes**: Position, color, UVs, custom data
    - **Explicit control**: When you need more than image shaders can provide

    For more advanced examples, see the `globe_pipeline.py` demo with texture mapping.
    """
    )
    return


if __name__ == "__main__":
    app.run()
