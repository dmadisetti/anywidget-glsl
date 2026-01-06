# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "anywidget==0.9.18",
#   "marimo",
#   "numpy",
#   "traitlets",
#   "pillow",
# ]
# ///

# ruff: noqa: B018

import marimo

__generated_with = "0.17.2"
app = marimo.App()

with app.setup(hide_code=True):
    from math import cos, pi, sin

    import marimo as mo
    import numpy as np
    from PIL import Image

    from anywidget_glsl import uniform
    from anywidget_glsl.pipeline import (
        Color,
        FragmentProgram,
        In,
        IndexBuffer,
        Out,
        PipelineFactory,
        VertexProgram,
    )


@app.cell(hide_code=True)
def _():
    mo.md(
        r"""
    # Sphere (Textured, Pipeline)

    A textured sphere using the pipeline API and a simple UV‑sphere mesh.
    The vertex stage consumes `pos: vec3` sphere vertices, rotates with the
    mouse, computes equirectangular UVs and gl_Position; the fragment stage
    samples the Earth map and adds a bit of diffuse shading.
    """
    )
    return


@app.class_definition
class SphereVert(VertexProgram):
    time = True
    mouse = True
    primitive = "triangles"

    pos = In[uniform.Vec3](loc=0).tag(sync=True)
    index = IndexBuffer().tag(sync=True)
    v_obj = Out[uniform.Vec3]()  # unit object-space direction (for UVs in frag)
    v_norm = Out[uniform.Vec3]()  # world/view-space normal for lighting
    gl_Position = Out[uniform.Vec4]()

    _glsl = r"""
    const float PI = 3.141592653589793;

    mat3 rotY(float a){
      float c = cos(a), s = sin(a);
      return mat3(
        c, 0.0, -s,
        0.0, 1.0, 0.0,
        s, 0.0,  c
      );
    }
    mat3 rotX(float a){
      float c = cos(a), s = sin(a);
      return mat3(
        1.0, 0.0, 0.0,
        0.0,  c,  s,
        0.0, -s,  c
      );
    }

    // perspective with auto camera distance to fit the sphere
    vec4 project(vec3 Pw, float fovY, float aspect, float zNear, float zFar, float camZ){
      float f = 1.0 / tan(0.5 * fovY);
      mat4 P = mat4(
        f/aspect, 0.0, 0.0,  0.0,
        0.0,      f,   0.0,  0.0,
        0.0,      0.0, (zFar+zNear)/(zNear-zFar), -1.0,
        0.0,      0.0, (2.0*zFar*zNear)/(zNear-zFar), 0.0
      );
      vec3 Pc = vec3(Pw.x, Pw.y, Pw.z - camZ);
      return P * vec4(Pc, 1.0);
    }

    void main(){
      // object-space direction
      vec3 p = normalize(pos);
      v_obj = p;                       // pass unrotated for UVs (seam-safe)

      // rotation (auto + mouse)
      float autoYaw    = 0.25 * iTime;
      float yawMouse   = (iMouse.x / max(iResolution.x, 1.0) - 0.5) * 2.0*PI;
      float pitchMouse = (iMouse.y / max(iResolution.y, 1.0) - 0.5) * PI;
      vec3 pr = rotX(pitchMouse) * (rotY(autoYaw + yawMouse) * p);

      // world position with radius
      float radius = 1.0;
      vec3 Pw = pr * radius;

      // choose camera distance so projected radius fits a padding (e.g., 0.9 NDC)
      float aspect = iResolution.x / max(iResolution.y, 1.0);
      float fovY   = radians(50.0);
      float f      = 1.0 / tan(0.5 * fovY);
      float pad    = 0.9;                 // < 1 shrinks inside frame
      float camZ   = (f * radius) / pad;  // ensures f*R/camZ ~= pad

      v_norm = normalize(pr);
      gl_Position = project(Pw, fovY, aspect, 0.1, 100.0, camZ);
    }
    """


@app.class_definition
class SphereFrag(FragmentProgram):
    time = True
    v_obj = SphereVert.v_obj  # use object-space vector to compute UVs here
    v_norm = SphereVert.v_norm
    earth = uniform.Texture2D().tag(sync=True)
    color0 = Color[uniform.Vec4](loc=0)

    _glsl = r"""
const float PI = 3.141592653589793;

void main() {
  vec3 p = normalize(v_obj);
  float lon = atan(p.z, p.x);
  float lat = asin(clamp(p.y, -1.0, 1.0));

  // Flip horizontally so east/west match the texture
  float u = (PI - lon) / (2.0 * PI);
  u = fract(u);
  float v = 0.5 - lat / PI;

  vec3 texel = texture(earth, vec2(u, clamp(v, 0.0, 1.0))).rgb;

  vec3 L = normalize(vec3(0.3, 0.5, 1.0));
  float diff = max(0.0, dot(normalize(v_norm), L));
  vec3 col = texel * (0.25 + 0.75 * diff);
  color0 = vec4(col, 1.0);
}
    """


@app.cell
def _():
    SpherePipeline = PipelineFactory(SphereFrag.color0)
    return (SpherePipeline,)


@app.cell
def _(SpherePipeline):
    def sphere_mesh_indexed(n_lon: int = 96, n_lat: int = 48) -> tuple[np.ndarray, np.ndarray]:
        # Create (n_lat+1)*(n_lon+1) grid of vertices
        verts = np.zeros(((n_lat + 1) * (n_lon + 1), 3), dtype=np.float32)
        for j in range(n_lat + 1):
            lat = -pi / 2 + j * (pi / n_lat)
            y = sin(lat)
            r = cos(lat)
            for i in range(n_lon + 1):
                lon = -pi + i * (2 * pi / n_lon)
                x = r * sin(lon)
                z = r * cos(lon)
                verts[j * (n_lon + 1) + i] = (x, y, z)
        # Build indices (two triangles per quad)
        idx = []
        for j in range(n_lat):
            for i in range(n_lon):
                i0 = j * (n_lon + 1) + i
                i1 = i0 + 1
                i2 = i0 + (n_lon + 1)
                i3 = i2 + 1
                idx.extend([i0, i1, i3, i0, i3, i2])
        indices = np.asarray(idx, dtype=np.uint32)
        return verts, indices

    try:
        img = Image.open("equirectangular.png").convert("RGBA")
        earth = np.array(img)
    except Exception:
        earth = np.ones((2, 2, 4), dtype=np.uint8) * 200

    pos, index = sphere_mesh_indexed(96, 48)
    widget = SpherePipeline(pos=pos, index=index, earth=earth, width=1024, height=512)
    widget
    return earth, index, pos


@app.class_definition
class SphereToMercatorVert(VertexProgram):
    time = True
    mouse = True
    primitive = "triangles"

    pos = In[uniform.Vec3](loc=0).tag(sync=True)
    index = IndexBuffer().tag(sync=True)

    # Controls
    uDuration = uniform.Float(2.0).tag(sync=True)  # seconds
    uFovYDeg = uniform.Float(50.0).tag(sync=True)  # sphere view FOV
    uPad = uniform.Float(0.92).tag(sync=True)  # frame padding

    # varyings
    v_obj = Out[uniform.Vec3]()  # unrotated for seam-safe UVs in frag
    v_norm = Out[uniform.Vec3]()  # for simple lighting
    gl_Position = Out[uniform.Vec4]()

    _glsl = r"""
    const float PI = 3.141592653589793;
    const float HALF_PI = 1.5707963267948966;
    const float MAX_LAT = 1.4844222297453323; // ~85.05113°

    // your mesh uses: x = r*sin(lon), z = r*cos(lon)
    void lonlat_from_dir(vec3 p, out float lon, out float lat){
      lon = atan(p.x, p.z);                 // [-π, π]
      lat = asin(clamp(p.y, -1.0, 1.0));    // [-π/2, π/2]
    }

    float mercY(float phi){
      float p = clamp(phi, -MAX_LAT, MAX_LAT);
      return log(tan(0.7853981633974483 + 0.5*p));
    }

    // minimal perspective to NDC (no external matrices)
    vec4 project_sphere_to_ndc(vec3 Pw, float fovY, float aspect, float pad){
      float f = 1.0 / tan(0.5 * fovY);
      float camZ = (f / pad);     // unit sphere fits with padding
      vec3  Pc   = vec3(Pw.x, Pw.y, Pw.z - camZ);

      mat4 P = mat4(
        f/aspect, 0.0, 0.0,  0.0,
        0.0,      f,   0.0,  0.0,
        0.0,      0.0, (100.0+0.1)/(0.1-100.0), -1.0,
        0.0,      0.0, (2.0*100.0*0.1)/(0.1-100.0), 0.0
      );
      return P * vec4(Pc, 1.0);
    }

    // Map (lon,lat) -> Mercator in NDC (x,y in [-1,1])
    vec4 mercator_to_ndc(float lon, float lat){
      float ymax = mercY(MAX_LAT);
      float X = (lon / PI);            // matches u = (PI - lon)/(2π)
      float Y =  mercY(lat) / ymax;
      return vec4(X, Y, 0.0, 1.0);
    }

    mat3 rotY(float a){ float c=cos(a), s=sin(a);
      return mat3(c,0.0,-s,  0.0,1.0,0.0,  s,0.0,c);
    }
    mat3 rotX(float a){ float c=cos(a), s=sin(a);
      return mat3(1.0,0.0,0.0,  0.0,c,s,  0.0,-s,c);
    }

    void main(){
      // Object-space direction
      vec3 p = normalize(pos);
      v_obj = p;

      // Angles
      float lon, lat;
      lonlat_from_dir(p, lon, lat);

      // View rotation for the spherical endpoint (just for camera feel)
      float autoYaw    = 0.25 * iTime;
      float yawMouse   = (iMouse.x / max(iResolution.x, 1.0) - 0.5) * 2.0*PI;
      float pitchMouse = (iMouse.y / max(iResolution.y, 1.0) - 0.5) * PI;
      vec3 ps = rotX(pitchMouse) * (rotY(autoYaw + yawMouse) * p); // on unit sphere

      // Endpoints in CLIP/NDC space
      float aspect = iResolution.x / max(iResolution.y, 1.0);
      float fovY   = radians(uFovYDeg);

      vec4 clipSphere = project_sphere_to_ndc(ps, fovY, aspect, uPad);
      vec4 clipMerc   = mercator_to_ndc(lon, lat);

      // Time easing
      float t = smoothstep(0.0, 1.0, clamp(sin(iTime) / max(uDuration, 1e-6), 0.0, 1.0));

      // Interpolate projections (fold-free path)
      gl_Position = mix(clipSphere, clipMerc, t);

      // Lighting normal blends from sphere normal to +Z (flat)
      vec3 nSphere = ps;
      vec3 nPlane  = vec3(0.0, 0.0, 1.0);
      v_norm = normalize(mix(nSphere, nPlane, t));
    }
    """


@app.class_definition
class SphereToMercatorFrag(FragmentProgram):
    time = True
    v_obj = SphereToMercatorVert.v_obj
    v_norm = SphereToMercatorVert.v_norm

    earth = uniform.Texture2D().tag(sync=True)
    color0 = Color[uniform.Vec4](loc=0)

    _glsl = r"""
    const float PI = 3.141592653589793;

    void main(){
      // seam-safe UVs from unrotated object-space vector
      vec3 p = normalize(v_obj);
      float lon = atan(p.z, p.x);
      float lat = asin(clamp(p.y, -1.0, 1.0));

      // flip U so equirectangular texture orientation matches
      float u = (PI - lon) / (2.0 * PI);
      u = fract(u); // wrap
      float v = 0.5 - lat / PI;

      vec3 texel = texture(earth, vec2(u, clamp(v, 0.0, 1.0))).rgb;

      // simple diffuse for depth
      vec3 L = normalize(vec3(0.3, 0.5, 1.0));
      float diff = max(0.0, dot(normalize(v_norm), L));
      vec3 col = texel * (0.25 + 0.75 * diff);

      color0 = vec4(col, 1.0);
    }
    """


@app.cell
def _(earth, index, pos):
    # Keep getting: Uniform `iFrame` is not linkable between attached shaders.
    # Is this a browser issue?

    SphereMercatorPipeline = PipelineFactory(SphereToMercatorFrag.color0)

    # same mesh + texture as before
    SphereMercatorPipeline(
        pos=pos,
        index=index,
        earth=earth,
        width=1024,
        height=512,
        uDuration=1.0,
        uRadius=1.0,
        uPlaneScale=1.5,
        uFovYDeg=10.0,
        uPad=0.92,
    )
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
