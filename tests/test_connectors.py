"""
Tests for the string-free connector system.
"""

from anywidget_glsl import ToyGLSL
from anywidget_glsl.connectors import ConnectorRef, Output


class TestConnectorBasics:
    """Test basic connector functionality."""

    def test_output_creation(self):
        """Test creating an Output descriptor."""
        output = Output("sampler2D")
        assert output._glsl_type == "sampler2D"

    def test_output_on_class(self):
        """Test Output descriptor on a class."""

        class ShaderWithOutput(ToyGLSL):
            frag = Output("sampler2D")
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.0); }"

        assert hasattr(ShaderWithOutput, "frag")
        # Accessing .frag returns a ConnectorRef (descriptor __get__ is called)
        assert isinstance(ShaderWithOutput.frag, ConnectorRef)
        assert ShaderWithOutput.frag.glsl_type == "sampler2D"

    def test_connector_ref_creation(self):
        """Test creating a ConnectorRef."""

        class DummyShader(ToyGLSL):
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.0); }"

        ref = ConnectorRef(owner=DummyShader, attr="frag", glsl_type="sampler2D")
        assert isinstance(ref, ConnectorRef)
        assert ref.owner == DummyShader
        assert ref.attr == "frag"
        assert ref.glsl_type == "sampler2D"


class TestStringFreeWiring:
    """Test string-free shader wiring using connectors."""

    def test_simple_connection(self):
        """Test connecting two shaders without string names."""

        class SourceShader(ToyGLSL):
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                fragColor = vec4(uv, 0.0, 1.0);
            }
            """

        class ConsumerShader(ToyGLSL):
            source = SourceShader.frag  # Wire using class attribute
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                vec3 src = texture(source, uv).rgb;
                fragColor = vec4(1.0 - src, 1.0);
            }
            """

        # Create consumer - source should be pulled in automatically
        widget = ConsumerShader()
        assert hasattr(widget, "source")

    def test_multi_source_connection(self):
        """Test shader with multiple source inputs."""

        class SourceA(ToyGLSL):
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                fragColor = vec4(1.0, 0.0, 0.0, 1.0);
            }
            """

        class SourceB(ToyGLSL):
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                fragColor = vec4(0.0, 1.0, 0.0, 1.0);
            }
            """

        class Mixer(ToyGLSL):
            input_a = SourceA.frag
            input_b = SourceB.frag
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                vec3 a = texture(input_a, uv).rgb;
                vec3 b = texture(input_b, uv).rgb;
                fragColor = vec4(mix(a, b, 0.5), 1.0);
            }
            """

        widget = Mixer()
        assert hasattr(widget, "input_a")
        assert hasattr(widget, "input_b")

    def test_chained_connections(self):
        """Test chaining multiple shaders."""

        class Step1(ToyGLSL):
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.2); }"

        class Step2(ToyGLSL):
            prev = Step1.frag
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                vec3 p = texture(prev, uv).rgb;
                fragColor = vec4(p * 2.0, 1.0);
            }
            """

        class Step3(ToyGLSL):
            prev = Step2.frag
            _glsl = """
            void mainImage(out vec4 fragColor, in vec2 fragCoord) {
                vec2 uv = fragCoord / iResolution.xy;
                vec3 p = texture(prev, uv).rgb;
                fragColor = vec4(1.0 - p, 1.0);
            }
            """

        # Create final step - should pull in entire chain
        widget = Step3()
        assert hasattr(widget, "prev")


class TestOutputTypes:
    """Test Output descriptor with different GLSL types."""

    def test_sampler2d_output(self):
        """Test Output with sampler2D type."""

        class Shader(ToyGLSL):
            out = Output("sampler2D")
            _glsl = "void mainImage(out vec4 c, in vec2 p) { c = vec4(0.0); }"

        assert Shader.out.glsl_type == "sampler2D"

    def test_custom_output_type(self):
        """Test Output with custom GLSL type."""
        # While ToyGLSL primarily uses sampler2D, the Output descriptor
        # can technically hold other types for future extensions
        output = Output("vec4")
        assert output._glsl_type == "vec4"
