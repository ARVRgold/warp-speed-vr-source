// 0.2.0 CUT & PASTE paper, tape and ink surfaces. Vertex colour x tint x texture; optional halftone of the
// texture (photos), a printed dot function in UV space so it mipmaps instead of shimmering.
// World surfaces: opaque, depth tested, depth written. Head-locked HUD band: blended (tape at 92 %), ZTest Always.
Shader "Ashfall/ZinePaper"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Halftone ("Halftone amount (0 = full photo)", Range(0,1)) = 0
        _HalftoneCells ("Halftone cells across U", Float) = 60
        _HalftoneInk ("Halftone ink", Color) = (0.082,0.075,0.075,1)
        _HalftonePaper ("Halftone paper", Color) = (0.69,0.66,0.6,1)
        _Backdrop ("Composite texture alpha over the halftone paper (photos with clear backgrounds)", Range(0,1)) = 0
        _Silhouette ("At rest: crisp toner silhouette from the alpha instead of halftone dots (gun icons)", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest ("Depth test", Float) = 4
        [Enum(Off,0,On,1)] _ZWrite ("Depth write", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend ("Src blend", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend ("Dst blend", Float) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 0
        // 0.2.0 scroll windows (ZineScroll): two world planes; a pixel is kept where dot(plane, (world, 1)) >= 0. Default keeps all.
        _ZineClipTop ("Scroll clip plane A", Vector) = (0,0,0,1)
        _ZineClipBottom ("Scroll clip plane B", Vector) = (0,0,0,1)
    }
    SubShader
    {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" "IgnoreProjector"="True" }
        Pass
        {
            ZTest [_ZTest] ZWrite [_ZWrite] Cull [_Cull] Blend [_SrcBlend] [_DstBlend]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            struct appdata { float4 vertex:POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 vertex:SV_POSITION; float2 uv:TEXCOORD0; float4 color:COLOR; float3 world:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            sampler2D _MainTex; float4 _MainTex_ST; float4 _Color; float _Halftone, _HalftoneCells, _Backdrop, _Silhouette; float4 _HalftoneInk, _HalftonePaper; float4 _ZineClipTop, _ZineClipBottom;
            v2f vert(appdata v)
            {
                v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.vertex = UnityObjectToClipPos(v.vertex); o.uv = TRANSFORM_TEX(v.uv, _MainTex); o.color = v.color * _Color; o.world = mul(unity_ObjectToWorld, v.vertex).xyz; return o;
            }
            half4 frag(v2f i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                clip(dot(_ZineClipTop, float4(i.world, 1))); clip(dot(_ZineClipBottom, float4(i.world, 1)));
                half4 photo = tex2D(_MainTex, i.uv);
                // 0.2.0 gear: gun icons have clear backgrounds; print them on the card paper (opaque result, never see-through).
                half rawAlpha = photo.a;
                if (_Backdrop > 0.5) { photo.rgb = lerp(_HalftonePaper.rgb, photo.rgb, photo.a); photo.a = 1; }
                if (_Silhouette > 0.5 && _Halftone > 0.001)
                {
                    // 0.2.0 gear at rest: dark gun on light paper with a crisp edge, so each gun reads by its shape at the wall;
                    // highlights lift toward grey so the receiver, magazine and stock stay distinguishable.
                    half lumS = dot(photo.rgb, half3(0.299, 0.587, 0.114));
                    half3 ink = lerp(_HalftoneInk.rgb, lerp(_HalftoneInk.rgb, _HalftonePaper.rgb, 0.42), smoothstep(0.45, 0.95, lumS));
                    half3 printed = lerp(_HalftonePaper.rgb, ink, smoothstep(0.3, 0.6, rawAlpha));
                    photo.rgb = lerp(photo.rgb, printed, _Halftone);
                }
                else if (_Halftone > 0.001)
                {
                    // 45-degree screen, dot area = ink coverage. fwidth keeps the edge one pixel soft at any distance.
                    float2 g = float2(i.uv.x + i.uv.y, i.uv.y - i.uv.x) * _HalftoneCells * 0.7071;
                    float2 cell = frac(g) - 0.5;
                    half lum = dot(photo.rgb, half3(0.299, 0.587, 0.114));
                    float radius = sqrt(saturate(1.0 - lum)) * 0.62;
                    float d = length(cell);
                    float w = max(fwidth(d), 1e-4);
                    half ink = 1.0 - smoothstep(radius - w, radius + w, d);
                    half4 dots = lerp(_HalftonePaper, _HalftoneInk, ink);
                    photo.rgb = lerp(photo.rgb, dots.rgb, _Halftone);
                }
                return photo * i.color;
            }
            ENDHLSL
        }
    }
}
