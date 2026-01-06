"""
Tests for GLSLWidget and ToyGLSL widget classes.
"""

from anywidget_glsl import ToyGLSL, uniform


class TestGLSLWidgetBasics:
    """Test basic GLSLWidget functionality."""

    def test_simple_shader_creation(self):
        """Test creating a simple ToyGLSL shader."""

        class SimpleShader(ToyGLSL):
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                fragColor = vec4(1.0, 0.0, 0.0, 1.0);
            }
            """

        widget = SimpleShader()
        assert widget is not None
        assert hasattr(widget, "glsl")
        assert "mainImage" in widget.glsl

    def test_shader_with_time(self):
        """Test shader with time uniform enabled."""

        class AnimatedShader(ToyGLSL):
            time = True
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                fragColor = vec4(uv, sin(iTime), 1.0);
            }
            """

        widget = AnimatedShader()
        assert widget._time is True

    def test_shader_with_mouse(self):
        """Test shader with mouse uniform enabled."""

        class InteractiveShader(ToyGLSL):
            mouse = True
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                vec2 m = iMouse.xy / iResolution.xy;
                fragColor = vec4(uv - m, 0.0, 1.0);
            }
            """

        widget = InteractiveShader()
        assert widget._mouse is True

    def test_shader_with_webcam(self):
        """Test shader with webcam uniform enabled."""

        class WebcamShader(ToyGLSL):
            webcam = True
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                fragColor = texture(iWebcam, uv);
            }
            """

        widget = WebcamShader()
        assert widget._webcam is True

    def test_shader_with_keyboard(self):
        """Test shader with keyboard uniform enabled."""

        class KeyboardShader(ToyGLSL):
            keyboard = True
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                float key = texture(iKeyboard, vec2(uv.x, 0.5)).r;
                fragColor = vec4(vec3(key), 1.0);
            }
            """

        widget = KeyboardShader()
        assert widget._keyboard is True

    def test_shader_with_backbuffer(self):
        """Test shader with backbuffer enabled."""

        class FeedbackShader(ToyGLSL):
            backbuffer = True
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                vec4 prev = texture(iBackbuffer, uv);
                fragColor = prev * 0.95;
            }
            """

        widget = FeedbackShader()
        assert widget._backbuffer is True

    def test_shader_with_multiple_uniforms(self):
        """Test shader with multiple uniform flags."""

        class ComplexShader(ToyGLSL):
            time = True
            mouse = True
            backbuffer = True
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                fragColor = vec4(0.0);
            }
            """

        widget = ComplexShader()
        assert widget._time is True
        assert widget._mouse is True
        assert widget._backbuffer is True

    def test_widget_with_custom_size(self):
        """Test widget creation with custom width and height."""

        class SimpleShader(ToyGLSL):
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.0); }"

        widget = SimpleShader(width=640, height=480)
        assert widget._width == 640
        assert widget._height == 480


class TestToyGLSLWithCustomUniforms:
    """Test ToyGLSL with custom uniform declarations."""

    def test_shader_with_vec2_uniform(self):
        """Test shader with custom Vec2 uniform."""

        class ShaderWithVec2(ToyGLSL):
            offset = uniform.Vec2().tag(sync=True)
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy + offset;
                fragColor = vec4(uv, 0.0, 1.0);
            }
            """

        import numpy as np

        widget = ShaderWithVec2(offset=[0.5, 0.5])
        assert np.allclose(widget.offset, [0.5, 0.5])

    def test_shader_with_float_uniform(self):
        """Test shader with custom Float uniform."""

        class ShaderWithFloat(ToyGLSL):
            radius = uniform.Float().tag(sync=True)
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                float dist = length(uv - 0.5);
                float circle = step(dist, radius);
                fragColor = vec4(vec3(circle), 1.0);
            }
            """

        widget = ShaderWithFloat(radius=0.3)
        assert widget.radius == 0.3

    def test_shader_with_texture_uniform(self):
        """Test shader with Texture2D uniform."""

        class ShaderWithTexture(ToyGLSL):
            image = uniform.Texture2D().tag(sync=True)
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                fragColor = texture(image, uv);
            }
            """

        import numpy as np

        # Create a small test image
        img = np.random.randint(0, 256, size=(10, 10, 3), dtype=np.uint8)
        widget = ShaderWithTexture(image=img)
        assert widget.image.shape == (10, 10, 3)


class TestMultiPassShaders:
    """Test multi-pass shader composition."""

    def test_two_pass_composition(self):
        """Test composing two shader passes."""

        class PassA(ToyGLSL):
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                fragColor = vec4(uv, 0.0, 1.0);
            }
            """

        class PassB(ToyGLSL):
            _buffers = (PassA,)
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                vec3 a = texture(iPrevPass, uv).rgb;
                fragColor = vec4(1.0 - a, 1.0);
            }
            """

        widget = PassB()
        assert hasattr(widget, "_buffers")

    def test_three_pass_composition(self):
        """Test composing three shader passes."""

        class Pass1(ToyGLSL):
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.0); }"

        class Pass2(ToyGLSL):
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.5); }"

        class Pass3(ToyGLSL):
            _buffers = (Pass1, Pass2)
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(1.0); }"

        widget = Pass3()
        assert len(widget._buffers) == 2


class TestWidgetOutput:
    """Test widget output handle."""

    def test_output_handle_exists(self):
        """Test that ToyGLSL has frag output handle."""

        class SimpleShader(ToyGLSL):
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.0); }"

        assert hasattr(SimpleShader, "frag")
        assert SimpleShader.frag is not None

    def test_output_type(self):
        """Test output handle type."""
        from anywidget_glsl.connectors import ConnectorRef

        # Accessing .frag returns a ConnectorRef (descriptor __get__ is called)
        assert isinstance(ToyGLSL.frag, ConnectorRef)
        assert ToyGLSL.frag.glsl_type == "sampler2D"
