"""
Tests for uniform types and validation.
"""

import numpy as np
import pytest
from traitlets import HasTraits, TraitError

from anywidget_glsl import uniform


class TestScalarUniforms:
    """Test scalar uniform types (Float, Int)."""

    def test_float_scalar(self):
        """Test Float uniform with valid scalar value."""

        class Widget(HasTraits):
            value = uniform.Float()

        w = Widget()
        w.value = 3.14
        assert np.allclose(w.value, 3.14)

    def test_int_scalar(self):
        """Test Int uniform with valid integer value."""

        class Widget(HasTraits):
            value = uniform.Int()

        w = Widget()
        w.value = 42
        assert w.value == 42

    def test_float_from_int(self):
        """Test Float uniform accepts integer and converts to float."""

        class Widget(HasTraits):
            value = uniform.Float()

        w = Widget()
        w.value = 5
        assert w.value.dtype == np.float64

    def test_float_array_conversion(self):
        """Test Float uniform accepts single-element array."""

        class Widget(HasTraits):
            value = uniform.Float()

        w = Widget()
        w.value = np.array([2.5])
        assert np.allclose(w.value, 2.5)


class TestVectorUniforms:
    """Test vector uniform types (Vec2, Vec3, Vec4)."""

    def test_vec2_valid(self):
        """Test Vec2 uniform with valid 2D array."""

        class Widget(HasTraits):
            vec = uniform.Vec2()

        w = Widget()
        w.vec = [1.0, 2.0]
        assert w.vec.shape == (2,)
        assert np.allclose(w.vec, [1.0, 2.0])

    def test_vec3_valid(self):
        """Test Vec3 uniform with valid 3D array."""

        class Widget(HasTraits):
            vec = uniform.Vec3()

        w = Widget()
        w.vec = [1.0, 2.0, 3.0]
        assert w.vec.shape == (3,)
        assert np.allclose(w.vec, [1.0, 2.0, 3.0])

    def test_vec4_valid(self):
        """Test Vec4 uniform with valid 4D array."""

        class Widget(HasTraits):
            vec = uniform.Vec4()

        w = Widget()
        w.vec = [1.0, 2.0, 3.0, 4.0]
        assert w.vec.shape == (4,)

    def test_vec2_wrong_shape(self):
        """Test Vec2 uniform rejects wrong shape."""

        class Widget(HasTraits):
            vec = uniform.Vec2()

        w = Widget()
        with pytest.raises(TraitError, match="Expected shape"):
            w.vec = [1.0, 2.0, 3.0]  # Wrong: 3 elements instead of 2

    def test_vec2_int_variant(self):
        """Test Vec2Int uniform for integer vectors."""

        class Widget(HasTraits):
            vec = uniform.Vec2Int()

        w = Widget()
        w.vec = [10, 20]
        assert w.vec.dtype in (np.int32, np.int64)
        assert np.array_equal(w.vec, [10, 20])

    def test_vec_from_numpy(self):
        """Test vector uniform accepts numpy arrays."""

        class Widget(HasTraits):
            vec = uniform.Vec3()

        w = Widget()
        arr = np.array([1.5, 2.5, 3.5], dtype=np.float32)
        w.vec = arr
        assert np.allclose(w.vec, arr)


class TestMatrixUniforms:
    """Test matrix uniform types (Mat2, Mat3, Mat4)."""

    def test_mat2_valid(self):
        """Test Mat2 uniform with valid 2x2 matrix."""

        class Widget(HasTraits):
            mat = uniform.Mat2()

        w = Widget()
        w.mat = [[1.0, 2.0], [3.0, 4.0]]
        assert w.mat.shape == (2, 2)

    def test_mat3_valid(self):
        """Test Mat3 uniform with valid 3x3 matrix."""

        class Widget(HasTraits):
            mat = uniform.Mat3()

        w = Widget()
        identity = np.eye(3)
        w.mat = identity
        assert w.mat.shape == (3, 3)
        assert np.allclose(w.mat, identity)

    def test_mat4_valid(self):
        """Test Mat4 uniform with valid 4x4 matrix."""

        class Widget(HasTraits):
            mat = uniform.Mat4()

        w = Widget()
        identity = np.eye(4)
        w.mat = identity
        assert w.mat.shape == (4, 4)

    def test_mat2x3_rect(self):
        """Test rectangular matrix Mat2x3."""

        class Widget(HasTraits):
            mat = uniform.Mat2x3()

        w = Widget()
        w.mat = [[1, 2, 3], [4, 5, 6]]
        assert w.mat.shape == (2, 3)

    def test_mat_wrong_shape(self):
        """Test matrix uniform rejects wrong shape."""

        class Widget(HasTraits):
            mat = uniform.Mat3()

        w = Widget()
        with pytest.raises(TraitError, match="Expected shape"):
            w.mat = [[1, 2], [3, 4]]  # Wrong: 2x2 instead of 3x3


class TestTexture2D:
    """Test Texture2D uniform type."""

    def test_texture_rgb(self):
        """Test Texture2D with RGB data."""

        class Widget(HasTraits):
            tex = uniform.Texture2D()

        w = Widget()
        # Create 10x10 RGB image
        img = np.random.randint(0, 256, size=(10, 10, 3), dtype=np.uint8)
        w.tex = img
        assert w.tex.shape == (10, 10, 3)
        assert w.tex.dtype == np.uint8

    def test_texture_rgba(self):
        """Test Texture2D with RGBA data."""

        class Widget(HasTraits):
            tex = uniform.Texture2D()

        w = Widget()
        # Create 20x20 RGBA image
        img = np.random.randint(0, 256, size=(20, 20, 4), dtype=np.uint8)
        w.tex = img
        assert w.tex.shape == (20, 20, 4)

    def test_texture_float_conversion(self):
        """Test Texture2D converts float [0,1] to uint8 [0,255]."""

        class Widget(HasTraits):
            tex = uniform.Texture2D()

        w = Widget()
        # Create float image in range [0, 1]
        img_float = np.random.rand(15, 15, 3).astype(np.float32)
        w.tex = img_float
        assert w.tex.dtype == np.uint8
        assert w.tex.min() >= 0
        assert w.tex.max() <= 255

    def test_texture_wrong_dimensions(self):
        """Test Texture2D rejects wrong number of dimensions."""

        class Widget(HasTraits):
            tex = uniform.Texture2D()

        w = Widget()
        with pytest.raises(TraitError, match="must be 3D array"):
            w.tex = np.zeros((10, 10))  # Missing channel dimension

    def test_texture_wrong_channels(self):
        """Test Texture2D rejects invalid channel count."""

        class Widget(HasTraits):
            tex = uniform.Texture2D()

        w = Widget()
        with pytest.raises(TraitError, match="3 \\(RGB\\) or 4 \\(RGBA\\) channels"):
            w.tex = np.zeros((10, 10, 2))  # Only 2 channels

    def test_texture_wrong_dtype(self):
        """Test Texture2D rejects invalid dtype."""

        class Widget(HasTraits):
            tex = uniform.Texture2D()

        w = Widget()
        with pytest.raises(TraitError, match="dtype must be float or uint8"):
            img = np.zeros((10, 10, 3), dtype=np.int32)
            w.tex = img


class TestUniformClassGetitem:
    """Test Uniform[...] syntax for dynamic type lookup."""

    def test_vec_getitem_float(self):
        """Test Vec[2] returns Vec2."""
        VecType = uniform.Vec[2]
        assert VecType is uniform.Vec2

    def test_vec_getitem_int(self):
        """Test Vec[3, int] returns Vec3Int."""
        VecType = uniform.Vec[3, int]
        assert VecType is uniform.Vec3Int

    def test_mat_getitem_float(self):
        """Test Mat[3, 3] returns Mat3x3."""
        MatType = uniform.Mat[3, 3]
        assert MatType is uniform.Mat3x3

    def test_mat_getitem_int(self):
        """Test Mat[2, 2, int] returns Mat2x2Int."""
        MatType = uniform.Mat[2, 2, int]
        assert MatType is uniform.Mat2x2Int

    def test_scalar_getitem_float(self):
        """Test Scalar[float] returns registered type for dims=(1,), dtype=float."""
        # Note: Vec1 is registered later than Float for the same dims/dtype,
        # so the registry returns Vec1
        ScalarType = uniform.Scalar[1, float]
        assert ScalarType is uniform.Vec1

    def test_scalar_getitem_int(self):
        """Test Scalar[int] returns registered type for dims=(1,), dtype=int."""
        # Note: Vec1Int is registered later than Int for the same dims/dtype,
        # so the registry returns Vec1Int
        ScalarType = uniform.Scalar[1, int]
        assert ScalarType is uniform.Vec1Int


class TestGLFunctions:
    """Test GLSL type name generation."""

    def test_float_gl_func(self):
        """Test Float.gl_func() returns 'float'."""
        assert uniform.Float.gl_func() == "float"

    def test_int_gl_func(self):
        """Test Int.gl_func() returns 'int'."""
        assert uniform.Int.gl_func() == "int"

    def test_vec2_gl_func(self):
        """Test Vec2.gl_func() returns 'vec2'."""
        assert uniform.Vec2.gl_func() == "vec2"

    def test_vec3int_gl_func(self):
        """Test Vec3Int.gl_func() returns 'ivec3'."""
        assert uniform.Vec3Int.gl_func() == "ivec3"

    def test_mat3_gl_func(self):
        """Test Mat3.gl_func() returns 'mat3'."""
        assert uniform.Mat3.gl_func() == "mat3"

    def test_mat2x3_gl_func(self):
        """Test Mat2x3.gl_func() returns 'mat2x3'."""
        assert uniform.Mat2x3.gl_func() == "mat2x3"

    def test_texture2d_gl_func(self):
        """Test Texture2D.gl_func() returns 'sampler2D'."""
        assert uniform.Texture2D.gl_func() == "sampler2D"


class TestArrayUniforms:
    """Test Array uniform type for uniform arrays."""

    def test_array_vec3(self):
        """Test Array of Vec3."""

        class Widget(HasTraits):
            colors = uniform.Array[uniform.Vec3, 5]()

        w = Widget()
        data = np.random.rand(5, 3).astype(np.float32)
        w.colors = data
        assert w.colors.shape == (5, 3)

    def test_array_mat4(self):
        """Test Array of Mat4."""

        class Widget(HasTraits):
            transforms = uniform.Array[uniform.Mat4, 3]()

        w = Widget()
        data = np.random.rand(3, 4, 4).astype(np.float32)
        w.transforms = data
        assert w.transforms.shape == (3, 4, 4)

    def test_array_invalid_length(self):
        """Test Array rejects invalid length parameter."""
        with pytest.raises(TypeError, match="positive integer"):
            uniform.Array[uniform.Vec2, 0]

    def test_array_invalid_element(self):
        """Test Array rejects non-Uniform element type."""
        with pytest.raises(TypeError, match="must be a Uniform subclass"):
            uniform.Array[int, 5]
