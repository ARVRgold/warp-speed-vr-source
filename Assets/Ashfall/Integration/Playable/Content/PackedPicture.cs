#if UNITY_6000_0_OR_NEWER
using System;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// 0.5.2: loads a content picture whatever it is. The project holds PNG and JPG files; the packs beside the headset app
    /// carry the same pictures, under the same names, already in the form its graphics chip reads (tools/pack-pictures.py):
    /// no decoding on the main thread, and a quarter to a ninth of the memory. The first four bytes tell which one it is.
    /// </summary>
    public static class PackedPicture
    {
        const int Head=48;
        public static bool Is(byte[] bytes){return bytes!=null&&bytes.Length>Head&&bytes[0]=='R'&&bytes[1]=='2'&&bytes[2]=='6'&&bytes[3]=='T';}
        /// <summary>
        /// ImageConversion.LoadImage for both kinds: the texture keeps its color space, wrapping and filtering, and has mip
        /// levels when it was made with them. False when the bytes are not a picture.
        /// </summary>
        public static bool Load(Texture2D into,byte[] bytes,bool finish)
        {
            if(!Is(bytes))return ImageConversion.LoadImage(into,bytes,finish);
            int version=BitConverter.ToInt32(bytes,4),kind=BitConverter.ToInt32(bytes,8),block=BitConverter.ToInt32(bytes,12);
            int width=BitConverter.ToInt32(bytes,20),height=BitConverter.ToInt32(bytes,24),size=BitConverter.ToInt32(bytes,44);
            if(version!=1||width<1||height<1||width>8192||height>8192||size!=bytes.Length-Head)return false;
            TextureFormat format;
            if(kind==0&&block==4)format=TextureFormat.ASTC_4x4;
            else if(kind==0&&block==5)format=TextureFormat.ASTC_5x5;
            else if(kind==0&&block==6)format=TextureFormat.ASTC_6x6;
            else return false;
            if(!into.Reinitialize(width,height,GraphicsFormatUtility.GetGraphicsFormat(format,into.isDataSRGB),into.mipmapCount>1))return false;
            // Largest level first, as the engine keeps them; without mip levels only the first is taken.
            var levels=into.GetRawTextureData<byte>();if(levels.Length>size)return false;
            NativeArray<byte>.Copy(bytes,Head,levels,0,levels.Length);into.Apply(false,finish);return true;
        }
    }
}
#endif
