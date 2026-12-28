Shader "Hidden/Ashfall/R244OutfitCutout"
{
    Properties
    {
        _MainTex("Color", 2D) = "white" {}
        _CutoutMask("Coverage", 2D) = "white" {}
    }
    SubShader
    {
        Pass
        {
            ZTest Always Cull Off ZWrite Off
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            sampler2D _CutoutMask;
            half4 frag(v2f_img i) : SV_Target
            {
                return half4(tex2D(_MainTex, i.uv).rgb, tex2D(_CutoutMask, i.uv).r);
            }
            ENDCG
        }
    }
}
