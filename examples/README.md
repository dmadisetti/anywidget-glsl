# anywidget-glsl Examples

This directory contains example notebooks demonstrating various features of anywidget-glsl. All examples are marimo notebooks that can be run interactively.

## Running Examples

```bash
# Install anywidget-glsl first
pip install anywidget-glsl

# Run any example with marimo
marimo edit examples/basic_shader.py
```

## Example Index

### 1. Basic Shaders (`basic_shader.py`)

Simple animated shaders to get started.

- **Rainbow Gradient**: Animated color palette using cosine functions
- **Pulsing Circle**: Time-based animation
- **Animated Waves**: Sine wave patterns
- **Tunnel Effect**: Classic demo scene effect

**Concepts**: ToyGLSL basics, `iTime` uniform, normalized coordinates

---

### 2. Interactive Uniforms (`interactive_uniforms.py`)

Demonstrates interactive inputs and real-time user interaction.

- **Mouse Following**: Shader that responds to cursor position
- **Mouse Paint**: Draw with click and drag
- **Ripples**: Click to create wave effects
- **Webcam Effect**: Live webcam feed with distortion
- **Keyboard Visualization**: Visual keyboard input display

**Concepts**: `iMouse`, `iWebcam`, `iKeyboard`, interactivity

---

### 3. Multi-Pass & Feedback (`multipass_feedback.py`)

Advanced composition with multiple shader passes and feedback loops.

- **Multi-Pass Blur**: Content generation followed by blur pass
- **Trail Effect**: Persistent trails using backbuffer
- **Feedback Loop**: Complex emergent patterns from feedback
- **Three-Pass Composition**: Scene → Post-process → Composite
- **Reaction-Diffusion**: Gray-Scott simulation

**Concepts**: `_buffers`, `backbuffer`, `iPrevPass`, `iBackbuffer`, multi-pass rendering

---

### 4. Pipeline API (`pipeline_demo.py`)

Vertex + fragment shader pipeline for advanced control.

- **Colored Triangle**: Basic vertex attributes (position, color)
- **Animated Points**: Time-based vertex animation
- **Textured Quad**: UV mapping and procedural textures
- **Per-Vertex Transformations**: Rotation and scale in vertex shader

**Concepts**: `VertexProgram`, `FragmentProgram`, `In`, `Out`, `Color`, varyings

---

### 5. Built-in Filters (`filters_demo.py`)

Using and combining the built-in filter effects.

- **Blur Filter**: Gaussian blur effect
- **Trail Filter**: Motion trails with decay
- **Combining Filters**: Chain multiple effects
- **Custom Decay**: Adjust persistence
- **Blur Radius Comparison**: Different blur intensities

**Concepts**: `Blur`, `Trail`, filter composition, connectors

---

### 6. General Demo (`example.py`)

Comprehensive demonstration of various features:

- ToyGLSL image shaders
- Connector system (string-free wiring)
- Maze solver demo (GPU BFS algorithm)
- Custom filters and effects

**Concepts**: Full API overview, connectors, demos

---

### 7. Globe Pipeline (`globe_pipeline.py`)

Advanced pipeline example with geographic visualization.

- Mercator projection in vertex shader
- Texture mapping (Earth texture)
- Attribute buffers for lat/lon data
- Camera controls and interaction

**Concepts**: Real-world pipeline usage, geospatial data, texture mapping

**Note**: Requires `equirectangular.png` texture (included)

---

## Learning Path

**Beginner**:
1. Start with `basic_shader.py` to learn ToyGLSL fundamentals
2. Explore `interactive_uniforms.py` for user interaction
3. Try `filters_demo.py` to use built-in effects

**Intermediate**:
4. Study `multipass_feedback.py` for composition techniques
5. Review `example.py` for connector patterns

**Advanced**:
6. Learn `pipeline_demo.py` for vertex shader control
7. Analyze `globe_pipeline.py` for real-world pipeline usage

## Additional Resources

- [Main README](../README.md) - Full API reference
- [CONTRIBUTING.md](../CONTRIBUTING.md) - Development guide
- [anywidget Gallery](https://anywidget.dev/gallery/) - More widget examples

## Tips

- All examples use marimo notebooks for interactive development
- Modify the shaders and see changes in real-time
- Check browser console for WebGL errors
- Use `Ctrl+C` in terminal to stop the marimo server

## Creating Your Own Examples

Use any example as a template:

```python
import marimo

app = marimo.App()

@app.cell
def __():
    from anywidget_glsl import ToyGLSL

    class MyShader(ToyGLSL):
        time = True
        _glsl = r"""
        void mainImage(out vec4 fragColor, in vec2 fragCoord) {
            // Your shader here
        }
        """

    MyShader()

if __name__ == "__main__":
    app.run()
```

Save as `my_shader.py` and run with:
```bash
marimo edit my_shader.py
```
