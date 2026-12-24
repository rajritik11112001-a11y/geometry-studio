import math
import streamlit as st

st.set_page_config(page_title="Geometry Studio", page_icon="📐", layout="wide")

st.markdown("""
<style>
.stApp {background: radial-gradient(ellipse at 10% 0%, #26346b 0%, transparent 42%), radial-gradient(ellipse at 95% 10%, #45205e 0%, transparent 40%), #101527; color:#edf2ff}
[data-testid="stSidebar"] {background:#171d35; border-right:1px solid #363e60}
[data-testid="stHeader"] {background:transparent}
.block-container {max-width:1250px; padding-top:2rem}
.hero {padding:26px 30px; border:1px solid #515b91; border-radius:24px; background:linear-gradient(115deg,#28386c,#38245a 65%,#193e51); margin-bottom:20px; box-shadow:0 12px 32px #080c243d}
.eyebrow {font-size:11px; font-weight:800; letter-spacing:3px; color:#78e6e1}
.hero h1 {font-size:clamp(32px,5vw,58px); line-height:1.1; margin:8px 0; color:#fff; letter-spacing:-2px}
.hero p {color:#c5d2f5; margin:8px 0 0}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#394467 !important; border-radius:20px !important; background:#19213a88}
.preview {background:linear-gradient(145deg,#172640,#272044); border:1px solid #424d77; border-radius:18px; overflow:hidden; padding:12px}
.preview svg {width:100%; max-height:330px; display:block}
.preview-label {color:#b6c8e9; font-size:12px; letter-spacing:1.5px; text-align:center; padding:8px}
.result {border:1px solid #46c6bd; border-radius:18px; background:linear-gradient(120deg,#153c46,#243454); padding:20px; margin-top:12px; overflow-wrap:anywhere}
.result strong {font-size:clamp(26px,4vw,44px); color:#78f2df; display:block; line-height:1.25}
[data-testid="stBaseButton-primary"] {background:linear-gradient(100deg,#6358d9,#147d91); border:1px solid #9388ff; border-radius:12px}
</style>
""", unsafe_allow_html=True)

SHAPES = {
    "2D Shapes": ["Triangle", "Circle", "Square", "Rectangle"],
    "3D Solids": ["Cube", "Cuboid", "Cylinder", "Cone", "Sphere", "Hemisphere", "Triangular Prism", "Square Pyramid"],
}
# Each dimension has a stable key so values survive shape and metric changes.
DIMS = {
    "Triangle": [("Base", "base"), ("Height", "height")],
    "Circle": [("Radius (r)", "r")],
    "Square": [("Side (a)", "a")],
    "Rectangle": [("Length (l)", "l"), ("Width (w)", "w")],
    "Cube": [("Edge length (a)", "a")],
    "Cuboid": [("Length (l)", "l"), ("Width (w)", "w"), ("Height (h)", "h")],
    "Cylinder": [("Radius (r)", "r"), ("Height (h)", "h")],
    "Cone": [("Base radius (r)", "r"), ("Vertical height (h)", "h")],
    "Sphere": [("Radius (r)", "r")],
    "Hemisphere": [("Radius (r)", "r")],
    "Triangular Prism": [("Triangle side A", "a"), ("Triangle side B", "b"), ("Triangle side C", "c"), ("Prism length", "length")],
    "Square Pyramid": [("Base side (a)", "a"), ("Vertical height (h)", "h")],
}
with st.sidebar:
    st.markdown("### 📐 Shape library")
    category = st.radio("Dimension", list(SHAPES)
    )
    shape = st.selectbox("Shape or solid", SHAPES[category])
    unit = st.selectbox("Measurement unit", ["units", "mm", "cm", "m", "in", "ft"])
    st.caption("All dimensions use the selected unit.")

def drawing(shape, values):
    # Schematic SVGs use a consistent viewBox. Rectangles and triangles adapt
    # their proportions to input values; other solids are illustrative.
    art = {
        "Triangle": '<polygon points="48,185 300,185 170,38"/><path class="guide" d="M170 38 V185"/>',
        "Circle": '<circle cx="175" cy="116" r="88"/><path class="guide" d="M175 116 H263"/><circle class="dot" cx="175" cy="116" r="4"/>',
        "Square": '<rect x="88" y="29" width="174" height="174"/>',
        "Rectangle": '<rect x="42" y="52" width="266" height="132"/>',
        "Cube": '<polygon points="65,77 218,77 218,205 65,205"/><polygon class="light" points="65,77 119,35 272,35 218,77"/><polygon class="dark" points="218,77 272,35 272,163 218,205"/>',
        "Cuboid": '<polygon points="35,86 237,86 237,185 35,185"/><polygon class="light" points="35,86 95,42 297,42 237,86"/><polygon class="dark" points="237,86 297,42 297,141 237,185"/>',
        "Cylinder": '<path d="M91 55 V173 A84 26 0 0 0 259 173 V55 Z"/><ellipse class="light" cx="175" cy="55" rx="84" ry="26"/>',
        "Cone": '<path d="M175 23 L76 177 A99 29 0 0 0 274 177 Z"/><path class="guide" d="M175 23 V177"/>',
        "Sphere": '<circle cx="175" cy="116" r="91"/><ellipse class="guide" cx="175" cy="116" rx="91" ry="29"/><ellipse class="guide" cx="175" cy="116" rx="32" ry="91"/>',
        "Hemisphere": '<path d="M77 151 A98 98 0 0 1 273 151 A98 30 0 0 1 77 151 Z"/><ellipse class="light" cx="175" cy="151" rx="98" ry="30"/>',
        "Triangular Prism": '<polygon points="44,182 118,48 192,182"/><polygon class="light" points="118,48 190,22 264,156 192,182"/><path class="guide" d="M44 182 L116 156 L190 22 M116 156 H264"/>',
        "Square Pyramid": '<polygon points="51,170 174,205 175,25"/><polygon class="dark" points="174,205 298,151 175,25"/><path class="guide" d="M175 25 V158"/>',
    }[shape]
    # Fit the live dimensions into the canvas while keeping the aspect ratio.
    if shape in ("Rectangle", "Triangle"):
        if shape == "Rectangle":
            width, height = values.get("l", 1), values.get("w", 1)
        elif "base" in values:
            width, height = values["base"], values["height"]
        else:
            a, b, c = values["a"], values["b"], values["c"]
            width = a
            if a > 0 and min(a+b-c, a+c-b, b+c-a) > 0:
                x = (a*a + c*c - b*b)/(2*a)
                height = math.sqrt(max(0, c*c-x*x))
            else:
                height = 0
        scale = min(270/max(width, 1e-12), 170/max(height, 1e-12))
        w, h = width*scale, height*scale
        x, y = (350-w)/2, (230-h)/2
        if shape == "Rectangle":
            art = f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"/>'
        else:
            apex = 175
            if "a" in values and values["a"] > 0 and height > 0:
                apex = x + ((values["a"]**2 + values["c"]**2 - values["b"]**2)/(2*values["a"]))*scale
            art = f'<polygon points="{x:.2f},{y+h:.2f} {x+w:.2f},{y+h:.2f} {apex:.2f},{y:.2f}"/><path class="guide" d="M{apex:.2f} {y:.2f} V{y+h:.2f}"/>'
    elif shape in ("Cylinder", "Cone"):
        ratio = max(values.get("h", 1), 1e-12)/max(values.get("r", 1), 1e-12)
        radius = min(105, 160/max(ratio, 1e-12))
        radius = max(12, radius)
        height = min(160, max(12, radius*ratio))
        bottom, top = 125 + height/2, 125 - height/2
        depth = radius*0.27
        if shape == "Cylinder":
            art = f'<path d="M{175-radius:.2f} {top:.2f} V{bottom:.2f} A{radius:.2f} {depth:.2f} 0 0 0 {175+radius:.2f} {bottom:.2f} V{top:.2f} Z"/><ellipse class="light" cx="175" cy="{top:.2f}" rx="{radius:.2f}" ry="{depth:.2f}"/>'
        else:
            art = f'<path d="M175 {top:.2f} L{175-radius:.2f} {bottom:.2f} A{radius:.2f} {depth:.2f} 0 0 0 {175+radius:.2f} {bottom:.2f} Z"/><path class="guide" d="M175 {top:.2f} V{bottom:.2f}"/>'
    return f"""<div class="preview"><svg viewBox="0 0 350 230" role="img" aria-label="{shape} schematic" xmlns="http://www.w3.org/2000/svg">
    <defs><linearGradient id="face" x2="1" y2="1"><stop stop-color="#5ce1d6" stop-opacity=".85"/><stop offset="1" stop-color="#7560eb" stop-opacity=".9"/></linearGradient>
    <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#899bd1" stroke-opacity=".17"/></pattern></defs>
    <rect width="350" height="230" fill="url(#grid)"/>
    <g fill="url(#face)" stroke="#a6f2ee" stroke-width="2" stroke-linejoin="round">
    <style>.light{{fill:#67dcd7}} .dark{{fill:#5648a8}} .guide{{fill:none;stroke:#e1eaff;stroke-dasharray:5 5;stroke-width:1.5}} .dot{{fill:white}}</style>{art}</g></svg>
    <div class="preview-label">SCHEMATIC · {shape.upper()}</div></div>"""

def calculate(shape, metric, v):
    pi = math.pi
    a, b, c = v.get("a", 0), v.get("b", 0), v.get("c", 0)
    r, h = v.get("r", 0), v.get("h", 0)
    l, w = v.get("l", 0), v.get("w", 0)
    if any(x <= 0 for x in v.values()):
        raise ValueError("All dimensions must be greater than zero.")
    if shape == "Triangle":
        if metric == "Area":
            return v["base"] * v["height"] / 2, r"A=\frac{1}{2}bh"
        if a+b <= c or a+c <= b or b+c <= a:
            raise ValueError("The sides must satisfy the triangle inequality.")
        return a+b+c, "P=a+b+c"
    if shape == "Circle":
        return (pi*r*r, r"A=\pi r^2") if metric == "Area" else (2*pi*r, r"C=2\pi r")
    if shape == "Square":
        return (a*a, "A=a^2") if metric == "Area" else (4*a, "P=4a")
    if shape == "Rectangle":
        return (l*w, r"A=l\times w") if metric == "Area" else (2*(l+w), "P=2(l+w)")
    if shape == "Cube":
        return {"Volume": (a**3,"V=a^3"), "Lateral Surface Area": (4*a*a,"LSA=4a^2"), "Total Surface Area": (6*a*a,"TSA=6a^2")}[metric]
    if shape == "Cuboid":
        return {"Volume": (l*w*h,"V=lwh"), "Lateral Surface Area": (2*h*(l+w),"LSA=2h(l+w)"), "Total Surface Area": (2*(l*w+w*h+h*l),"TSA=2(lw+wh+hl)")}[metric]
    if shape == "Cylinder":
        return {"Volume": (pi*r*r*h,r"V=\pi r^2h"), "Curved Surface Area": (2*pi*r*h,r"CSA=2\pi rh"), "Total Surface Area": (2*pi*r*(r+h),r"TSA=2\pi r(r+h)")}[metric]
    if shape == "Cone":
        s = math.hypot(r,h)
        return {"Volume": (pi*r*r*h/3,r"V=\frac{1}{3}\pi r^2h"), "Curved Surface Area": (pi*r*s,r"CSA=\pi rs"), "Total Surface Area": (pi*r*(r+s),r"TSA=\pi r(r+s)")}[metric]
    if shape == "Sphere":
        return (4*pi*r**3/3,r"V=\frac{4}{3}\pi r^3") if metric == "Volume" else (4*pi*r*r,r"SA=4\pi r^2")
    if shape == "Hemisphere":
        return {"Volume": (2*pi*r**3/3,r"V=\frac{2}{3}\pi r^3"), "Curved Surface Area": (2*pi*r*r,r"CSA=2\pi r^2"), "Total Surface Area": (3*pi*r*r,r"TSA=3\pi r^2")}[metric]
    if shape == "Triangular Prism":
        if a+b <= c or a+c <= b or b+c <= a:
            raise ValueError("The base sides must satisfy the triangle inequality.")
        s = (a+b+c)/2
        area = math.sqrt(s*(s-a)*(s-b)*(s-c))
        length = v["length"]
        return {"Volume": (area*length,r"V=A_{base}L"), "Lateral Surface Area": ((a+b+c)*length,r"LSA=P_{base}L"), "Total Surface Area": ((a+b+c)*length+2*area,r"TSA=LSA+2A_{base}")}[metric]
    s = math.hypot(h,a/2)
    return {"Volume": (a*a*h/3,r"V=\frac{1}{3}a^2h"), "Lateral Surface Area": (2*a*s,"LSA=2as"), "Total Surface Area": (a*a+2*a*s,"TSA=a^2+2as")}[metric]

st.markdown('<div class="hero"><div class="eyebrow">INTERACTIVE MATH WORKSPACE</div><h1>Geometry Studio</h1><p>Explore shapes, adjust dimensions and calculate measurements.</p></div>', unsafe_allow_html=True)
left, right = st.columns([1, 1], gap="large")
if category == "2D Shapes":
    metrics = ["Area", "Circumference" if shape == "Circle" else "Perimeter"]
elif shape == "Sphere":
    metrics = ["Volume", "Surface Area"]
elif shape in ("Cylinder", "Cone", "Hemisphere"):
    metrics = ["Volume", "Curved Surface Area", "Total Surface Area"]
else:
    metrics = ["Volume", "Lateral Surface Area", "Total Surface Area"]

with left:
    with st.container(border=True):
        st.markdown(f"### {shape}")
        metric = st.selectbox("Measurement", metrics, key=f"metric_{shape}")
        dims = DIMS[shape]
        if shape == "Triangle" and metric == "Perimeter":
            dims = [("Side A", "a"), ("Side B", "b"), ("Side C", "c")]
        values = {}
        for label, key in dims:
            values[key] = st.number_input(f"{label} · {unit}", min_value=0.0, value=1.0, step=0.5, key=f"dim_{shape}_{key}")
        calculate_clicked = st.button("Calculate measurement", type="primary", use_container_width=True)
        if calculate_clicked:
            st.session_state["calculation"] = (shape, metric, values.copy(), unit)
with right:
    st.markdown("### Shape preview")
    import streamlit.components.v1 as components
    components.html("<style>body{margin:0;font-family:system-ui}.preview{background:linear-gradient(145deg,#172640,#272044);border:1px solid #424d77;border-radius:18px;padding:12px}.preview svg{width:100%;height:245px;display:block}.preview-label{color:#b6c8e9;font-size:12px;letter-spacing:1.5px;text-align:center;padding:8px}</style>" + drawing(shape, values), height=310)
    if shape in ("Cone", "Square Pyramid"):
        slant = math.hypot(values.get("h", 0), values.get("r", 0) if shape == "Cone" else values.get("a", 0)/2)
        st.metric("Slant height", f"{slant:,.4f} {unit}")

record = st.session_state.get("calculation")
if record and record == (shape, metric, values, unit):
    try:
        result, formula = calculate(shape, metric, values)
        if not math.isfinite(result):
            raise ValueError("Dimensions are too large to calculate.")
        power = 3 if metric == "Volume" else 2 if "Area" in metric else 1
        suffix = unit + ("²" if power == 2 else "³" if power == 3 else "")
        st.markdown(f'<div class="result"><div class="eyebrow">CALCULATED RESULT</div><strong>{result:,.4f} {suffix}</strong><span>{shape} · {metric}</span></div>', unsafe_allow_html=True)
        st.latex(formula)
    except (ValueError, OverflowError) as exc:
        st.error(str(exc) or "Dimensions are too large to calculate.")
st.divider()
st.caption("Geometry Studio · Previews are schematic. Area uses square units and volume uses cubic units.")

