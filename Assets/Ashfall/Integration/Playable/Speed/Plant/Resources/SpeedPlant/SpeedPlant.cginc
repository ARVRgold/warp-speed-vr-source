// Shared by the three shaders of the running plant (Speed/Plant/SpeedPlant.cs, map HOT WAX): where a record hangs right now.
// The whole ride happens here, on the graphics chip: the script only sends the clock.
#ifndef SPEED_PLANT_INCLUDED
#define SPEED_PLANT_INCLUDED
#include "UnityCG.cginc"

sampler2D_float _Rail;      // the closed rail as evenly spaced points, map meters
sampler2D _RailLight;       // baked light along it, one row per direction: +x, -x, +z, -z (value / 200)
float4 _RailSize;           // points, length in meters, records, a record's middle below the rail
float4 _Ride;               // how far the belt is (laps), the beat (0 to 1), the clock in seconds, record radius
float4 _Heat;               // meters: glowing from, cools from, black at, labels from
float4 _Wear;               // meters: bare metal from, to; sleeve from, to
float4 _Shot[6];            // records somebody shot: number, seconds since, push x, push z

struct Hang { float3 pivot, along, side, n; float at, swing, age; float2 push; };

float Rand(float n) { return frac(sin(n * 12.9898 + 4.137) * 43758.5453); }

Hang HangAt(float id)
{
    Hang h; float lap = frac(id / _RailSize.z + _Ride.x), x = lap * _RailSize.x, i = floor(x);
    float3 a = tex2Dlod(_Rail, float4((i + .5) / _RailSize.x, .5, 0, 0)).xyz, b = tex2Dlod(_Rail, float4((i + 1.5) / _RailSize.x, .5, 0, 0)).xyz, d = b - a;
    h.at = lap * _RailSize.y; h.pivot = lerp(a, b, x - i); h.along = normalize(float3(d.x, 0, d.z) + float3(1e-5, 0, 0));
    float r = Rand(id), odd = fmod(id, 2) * 2 - 1, w = odd * lerp(.49, .91, r) + sin(_Ride.z * (.45 + .4 * r) + r * 40) * .15, s, c; sincos(w, s, c);
    h.n = float3(h.along.x * c - h.along.z * s, 0, h.along.x * s + h.along.z * c); h.side = float3(h.n.z, 0, -h.n.x);
    h.swing = -.085 * (.7 + .6 * r) * sin(6.28319 * (_Ride.y - .10 - .08 * r));
    h.age = -1; h.push = 0; for (int k = 0; k < 6; k++) if (abs(_Shot[k].x - id) < .5) { h.age = _Shot[k].y; h.push = _Shot[k].zw; }
    return h;
}

// Offset from the hook, turned by the swing (the hook is the hinge, the belt pulls along the rail).
float3 Swung(Hang h, float3 q)
{
    float s, c; sincos(h.swing, s, c); float a = dot(q, h.along); q += h.along * (a * c - q.y * s - a); q.y = a * s + q.y * c; return q;
}

float HeatAt(float at) { return at > _Heat.x ? smoothstep(_Heat.x, _Heat.x + 2.5, at) : saturate(1 - (at - _Heat.y) / (_Heat.z - _Heat.y)); }
#endif
