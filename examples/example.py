#!/usr/bin/env nix
#!nix shell --impure --expr ``(
#!nix     builtins.getFlake "path:/Users/dylan/src/monix#"
#!nix ).lib.moEnv {
#!nix     deps = ["cargo" "rustc" "clang" "maturin" "libiconv"];
#!nix     features = ["lsp"];
#!nix     mode = "notebook";
#!nix     python = "python313";
#!nix     # script = ./example.py;
#!nix }`` --command monix
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "anthropic==0.50.0",
#     "anywidget==0.9.18",
#     "marimo",
#     "numpy==2.2.5",
#     "traitlets==5.14.3",
#     "typing-extensions==4.13.2",
#     "uniform==0.2.2",
# ]
# ///

# ruff: noqa: B018
import marimo

__generated_with = "0.17.2"
app = marimo.App()

with app.setup:
    import marimo as mo

    from anywidget_glsl import ToyGLSL, uniform
    from anywidget_glsl.demos.maze import MazeConfig, MazeSolver
    from anywidget_glsl.filters import Blur, Trail


@app.cell
def _():
    mo.__version__
    return


@app.class_definition
class CheckerBoard(ToyGLSL):
    mouse: bool = False
    time: bool = False
    angle = uniform.Vec2().tag(sync=True)

    _glsl = r"""
    const float size = 25.0;
    mat2 rotate2d(float a) {
      return mat2(cos(a), -sin(a), sin(a), cos(a));
    }
    void mainImage(out vec4 fragColor, in vec2 fragCoord) {
      vec2 p = (fragCoord.xy - iResolution.xy / 2.0) * rotate2d(angle[1]);
      float k = float(mod(p.x, size * 2.0) < size == mod(p.y, size * 2.0) < size);
      fragColor = vec4(vec3(k), 1.0);
    }
    """


@app.cell
def _():
    v = CheckerBoard(angle=[0, 0])
    slider = mo.ui.slider(0, 1, step=0.1)
    mo.vstack([v, slider])
    return slider, v


@app.cell
def _(slider, v):
    v.angle = [0, slider.value]
    return


@app.class_definition
class Mouse(ToyGLSL):
    mouse: bool = True
    time: bool = True
    _glsl = """
    void mainImage( out vec4 fragColor, in vec2 fragCoord ) {
      if (distance(fragCoord, iMouse.xy) < 50.) {
        fragColor = vec4(1.,0.,0.,1.);

        // Left Click
      } else if (iMouse.z == 1.) {
        fragColor = vec4(1.,1.,.2,1.);

        // Right Click
      } else if (iMouse.w == 1.) {
        fragColor = vec4(1.,.2,1.,1.);

      } else {
        fragColor = vec4(0.1,0.1,0.1,1.);
      }
  }
    """


@app.cell
def _():
    Mouse()
    return


@app.class_definition
class Color(ToyGLSL):
    mouse: bool = True
    time: bool = True
    _glsl = """
    void mainImage( out vec4 fragColor, in vec2 fragCoord ) {
      // Normalized pixel coordinates (from 0 to 1)
      vec2 uv = fragCoord/iResolution.xy;

      // Time varying pixel color
      vec3 col = 0.5 + 0.5*cos(iTime+uv.xyx+vec3(0,2,4));

      // Output to screen
      fragColor = vec4(col,1.0);
  }"""


@app.cell
def _():
    Color()
    return


@app.class_definition
class WebcamBuf(ToyGLSL):
    webcam: bool = True
    _glsl = r"""
    void mainImage(out vec4 fragColor, in vec2 fragCoord){
      vec2 uv = fragCoord / iResolution.xy;
      fragColor = texture(iWebcam, uv);
    }
    """


@app.class_definition
class TrailsDemo(ToyGLSL):
    time: bool = True
    mouse: bool = True
    webcam: bool = True
    _buffers = (WebcamBuf, Trail)


@app.class_definition
class BlurCam(ToyGLSL):
    webcam: bool = True
    _buffers = (WebcamBuf, Blur[3])


@app.class_definition
class ConnA(ToyGLSL):
    time: bool = True
    _glsl = r"""
    void mainImage(out vec4 fragColor, in vec2 fragCoord){
      vec2 uv = fragCoord / iResolution.xy;
      float k = 0.5 + 0.5 * sin(12.0 * uv.x + iTime);
      fragColor = vec4(uv.x, k, uv.y, 1.0);
    }
    """


@app.class_definition
class ConnB(ToyGLSL):
    # Connect to ConnA's frag output
    src = ConnA.frag
    time: bool = True
    _glsl = r"""
    void mainImage(out vec4 fragColor, in vec2 fragCoord){
      vec2 uv = fragCoord / iResolution.xy;
      vec3 a = texture(src, uv).rgb;
      vec3 tint = 0.5 + 0.5 * cos(iTime + vec3(0.0, 2.0, 4.0));
      fragColor = vec4((1.0 - a) * tint, 1.0);
    }
    """


@app.cell
def _():
    ConnB()
    return


@app.cell
def _():
    mo.ui.tabs(
        {
            "Trails": TrailsDemo(),
            "Blur": BlurCam(),
            "Connectors": ConnB(),
            "Maze": MazeSolver(config=MazeConfig(cells_w=32, cells_h=18, seed=42)),
        }
    )
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
