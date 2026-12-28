using System.Collections.Generic;
using Ashfall.Core;
namespace Ashfall.Modules.WeaponHandling
{
    // Warp Speed 0.2.0 new guns (campaign/speed/v020/guns/ROSTER.md 1-9; stat table in
    // campaign/speed/v020/guns/scaffold/STATS.md). Every gun is original; names are ours.
    // Until a gun's own art lands its datums (Offer, Insert, Charging, scale) are the stand-in
    // donor's (R27WeaponArtGate.StandInArt). The art agent replaces them from <id>_datums.py emit_cs().
    // While an id is on R27WeaponArtGate.AwaitingArt players never see it.
    public sealed partial class SourceRifleDefinition
    {
        // 1 drum-fed .45 SMG BONESAW: big drum, slow heavy rounds, strong climb. Own-art datums from drum45_datums.py
        // emit_cs() at scale 1: the whole drum is the magazine (seat 0,-.066,.156), offered straight below it under the
        // grip cap; Charging is the brass knob on the left flank. While R27WeaponArtGate.StandInArt still lends drum45 the
        // ump art, Drum45StandIn keeps the ump donor datums.
        public static readonly SourceRifleDefinition Drum45=new SourceRifleDefinition("drum45",55,1,1f/10f,0,1f,
            new Float3(0f,-0.2385f,0.156f),new Float3(0f,-0.066f,0.156f),new Float3(-0.0395f,0.064f,0.186f),
            "BONESAW","smg",false,26,32,reloadScale:1f);
        static readonly SourceRifleDefinition Drum45StandIn=new SourceRifleDefinition("drum45",55,1,1f/10f,0,0.7182f,
            new Float3(6.497910122e-05f,-0.2268583542f,0.1539753314f),new Float3(6.497910122e-05f,-0.1062007542f,0.1539753314f),new Float3(-0.045f,0.064f,0.1f),
            "BONESAW","smg",false,26,32,reloadScale:1f);
        // 2 hyper-rate SMG SKITTER: empties 25 rounds in about one 1.25 s pass. Own-art datums from vec_datums.py emit_cs()
        // at scale 1: the sticker-bombed box magazine seats at (0,-.0805,.106) ahead of the grip, offered straight down;
        // Charging is the kingpin nut on the left flank. While R27WeaponArtGate.StandInArt still lends vec the mp9 art,
        // VecStandIn keeps the mp9 donor datums.
        public static readonly SourceRifleDefinition Vec=new SourceRifleDefinition("vec",25,1,1f/20f,0,1f,
            new Float3(0f,-0.2507f,0.106f),new Float3(0f,-0.0805f,0.106f),new Float3(-0.043f,0.066f,0.152f),
            "SKITTER","smg",false,17,21,reloadScale:1f);
        static readonly SourceRifleDefinition VecStandIn=new SourceRifleDefinition("vec",25,1,1f/20f,0,1f,
            new Float3(0f,-0.278f,0.03798250389f),new Float3(0f,-0.18f,0.03798250389f),new Float3(-0.045f,0.064f,0.1f),
            "SKITTER","smg",false,17,21,reloadScale:1f);
        // 3 .50 magazine hand cannon HEADSTONE (sidearm, dual-wield code 5). Own-art datums from hand50_datums.py emit_cs():
        // the 1911 grip/feed geometry at .55 with a longer slab slide; magazine seat (0,-.11,.041), offered straight down the
        // 1911 feed axis, slide grabbed at its rear serrations. While R27WeaponArtGate.StandInArt still lends hand50 the 1911
        // art, Hand50StandIn keeps the 1911 donor datums.
        public static readonly SourceRifleDefinition Hand50=new SourceRifleDefinition("hand50",7,1,1f/2.2f,0,.55f,
            new Float3(0f,-0.28595f,0.041f),new Float3(0f,-0.18795f,0.041f),new Float3(0f,0.076f,0.058f),
            "HEADSTONE","pistol",true,58,120,sourceManualControls:true,vrOpeningOnly:true);
        static readonly SourceRifleDefinition Hand50StandIn=new SourceRifleDefinition("hand50",7,1,1f/2.2f,0,.55f,
            new Float3(0,-.278f,.03945997842f),new Float3(0,-.18f,.03945997842f),new Float3(.00009799562f,.04938651152f,.2075922251f),
            "HEADSTONE","pistol",true,58,120,sourceManualControls:true,vrOpeningOnly:true);
        // 4 .50 anti-materiel semi-auto WRECKER. Host scales its vehicle/build damage (R24LanBallisticProfile.HardTarget).
        // Own-art datums from amr50_datums.py emit_cs() at scale 1: the dented steel box magazine seats at (0,-.043,.137)
        // ahead of the grip, offered straight down; Charging is the gear-knob on the left flank; the support hand holds the
        // bumper-bar fore-end at the default SupportPoint (0,-.025,.36). While R27WeaponArtGate.StandInArt still lends amr50
        // the fal art, Amr50StandIn keeps the fal donor datums.
        public static readonly SourceRifleDefinition Amr50=new SourceRifleDefinition("amr50",5,1,1f/1.2f,0,1f,
            new Float3(0f,-0.223f,0.137f),new Float3(0f,-0.043f,0.137f),new Float3(-0.06f,0.078f,0.226f),
            "WRECKER","sniper",true,90,170,reloadScale:1f,sourceManualControls:true,vrOpeningOnly:true);
        static readonly SourceRifleDefinition Amr50StandIn=new SourceRifleDefinition("amr50",5,1,1f/1.2f,0,1.037875f,
            new Float3(0,-.278f,.16448644208f),new Float3(0,-.18f,.16448644208f),new Float3(.00015203089f,.06701772309f,.15670422316f),
            "WRECKER","sniper",true,90,170,sourceManualControls:true,vrOpeningOnly:true);
        // 5 2-round hyperburst rifle DOUBLETAP: two rounds 1/30 s apart, .25 s recovery (host profile rate 30).
        // Own-art datums from hyper2_datums.py emit_cs() at scale 1: the drum-head-film box magazine seats at (0,-.061,.12)
        // ahead of the grip, offered straight down; Charging is the drum-key bow on the left flank; the support hand holds
        // the drum-shell handguard at (0,-.012,.318). While R27WeaponArtGate.StandInArt still lends hyper2 the mk18 art,
        // Hyper2StandIn keeps the mk18 donor datums.
        public static readonly SourceRifleDefinition Hyper2=new SourceRifleDefinition("hyper2",30,2,1f/30f,.25f,1f,
            new Float3(0f,-0.2396f,0.12f),new Float3(0f,-0.061f,0.12f),new Float3(-0.06f,0.071f,0.168f),
            "DOUBLETAP","rifle",false,26,36,reloadScale:1f);
        static readonly SourceRifleDefinition Hyper2StandIn=new SourceRifleDefinition("hyper2",30,2,1f/30f,.25f,.92f,
            new Float3(0,-.278f,.15f),new Float3(0,-.18f,.15f),new Float3(-.045f,.064f,.10f),
            "DOUBLETAP","rifle",false,26,36);
        // 6 pump shotgun PALLBEARER (E1 pellets + BoltAction): the rack is the fore-end (its Bolt part) pulled back.
        // Own-art datums from pump12_datums.py emit_cs(): the magazine is the detachable front tube (seat 0,.047,.6085),
        // offered straight below it under the stock toe; Charging is the fore-end grip. While R27WeaponArtGate.StandInArt
        // still lends pump12 the m1014 art, Pump12StandIn keeps the m1014 donor datums (Offer/Socket, Foregrip).
        public static readonly SourceRifleDefinition Pump12=new SourceRifleDefinition("pump12",6,1,1f/1.6f,0,1f,
            new Float3(0f,-0.1615f,0.6085f),new Float3(0f,0.047f,0.6085f),new Float3(0f,-0.025f,0.36f),
            "PALLBEARER","shells",true,110,110,boltAction:true,sourceManualControls:true,vrOpeningOnly:true,pellets:8,pelletSpread:3f);
        static readonly SourceRifleDefinition Pump12StandIn=new SourceRifleDefinition("pump12",6,1,1f/1.6f,0,1f,
            new Float3(0,-.25f,.14f),new Float3(0,-.10f,.14f),new Float3(0,-.025f,.36f),
            "PALLBEARER","shells",true,110,110,boltAction:true,sourceManualControls:true,vrOpeningOnly:true,pellets:8,pelletSpread:3f);
        // 7 drum-fed auto shotgun MOSHPIT (E1 pellets). Own-art datums from drum12_datums.py emit_cs(): the speaker drum seats at
        // (0,-.073,.162) under the receiver ahead of the grip and is offered straight below; Charging is the amp-knob handle in the
        // left-flank slot (racks 75 mm, travel 90). While R27WeaponArtGate.StandInArt still lends drum12 the m1014 art,
        // Drum12StandIn keeps the m1014 donor datums.
        public static readonly SourceRifleDefinition Drum12=new SourceRifleDefinition("drum12",20,1,1f/5f,0,1f,
            new Float3(0f,-0.2455f,0.162f),new Float3(0f,-0.073f,0.162f),new Float3(-0.042f,0.07f,0.196f),
            "MOSHPIT","shells",false,60,60,sourceManualControls:true,vrOpeningOnly:true,pellets:8,pelletSpread:4.5f);
        static readonly SourceRifleDefinition Drum12StandIn=new SourceRifleDefinition("drum12",20,1,1f/5f,0,1f,
            new Float3(0,-.25f,.14f),new Float3(0,-.10f,.14f),new Float3(.06f,.045f,.10f),
            "MOSHPIT","shells",false,60,60,sourceManualControls:true,vrOpeningOnly:true,pellets:8,pelletSpread:4.5f);
        // 8 crossbow NIGHTJAR: one bolt on the top-feed path (push the bolt forward onto the deck, then cock), 110 m/s, 400 m.
        // Own-art datums from xbow_datums.py emit_cs() at scale 1: the bolt seats on the rail at (0,.0445,.2905), offered
        // 120 mm behind and 136 mm above its seat; Charging is the T-bar cocking slide's knob on the left flank (mirrored for
        // left hands; the bar has a knob each side); the support hand holds the leather fore-end sleeve at the default
        // SupportPoint (0,-.025,.36). While R27WeaponArtGate.StandInArt still lends xbow the p90 art, XbowStandIn keeps the
        // p90 donor datums.
        public static readonly SourceRifleDefinition Xbow=new SourceRifleDefinition("xbow",1,1,1f/.8f,0,1f,
            new Float3(0f,0.18049f,0.1705f),new Float3(0f,0.04449f,0.2905f),new Float3(-0.047f,0.02f,0.26f),
            "NIGHTJAR","sniper",true,75,160,400,reloadScale:1f,topFeed:true,sourceManualControls:true,vrOpeningOnly:true);
        static readonly SourceRifleDefinition XbowStandIn=new SourceRifleDefinition("xbow",1,1,1f/.8f,0,0.72f,
            new Float3(1.25047113e-08f,0.1259907253f,-0.3401075027f),new Float3(1.25047113e-08f,0.05543516979f,-0.09955194718f),new Float3(-0.05f,0.064f,0.1f),
            "NIGHTJAR","sniper",true,75,160,400,reloadScale:0.72f,topFeed:true,sourceManualControls:true,vrOpeningOnly:true);
        // 9 lever action HANGMAN (s85 bolt-action rules: rack after every shot). Own art at scale 1 (lever_datums.py): the
        // magazine is the detachable front length of the tube under the barrel (seat = its bounds centre (0,.027,.5215)),
        // offered straight below; Charging is the sally on the lever ring, pulled straight back: R27LeverAction turns the
        // lever about its rear hinge pin so the ring follows the hand. While R27WeaponArtGate.StandInArt still lends lever the
        // s85 art, LeverStandIn keeps the s85 donor datums.
        public static readonly SourceRifleDefinition Lever=new SourceRifleDefinition("lever",8,1,1f/2.5f,0,1f,
            new Float3(0f,-0.1597f,0.5215f),new Float3(0f,0.027f,0.5215f),new Float3(0f,-0.098f,0.023f),
            "HANGMAN","rifle",true,48,80,reloadScale:1f,boltAction:true,sourceManualControls:true,vrOpeningOnly:true);
        static readonly SourceRifleDefinition LeverStandIn=new SourceRifleDefinition("lever",8,1,1f/2.5f,0,1.12f,
            new Float3(0,-.278f,.13077066646f),new Float3(0,-.18f,.13077066646f),new Float3(.01008660719f,.0540779233f,.18385013938f),
            "HANGMAN","rifle",true,48,80,boltAction:true,sourceManualControls:true,vrOpeningOnly:true);
        // 10 break-action grenade launcher CALLIOPE (the campaign's reward; ROSTER 10). One round in the breech, fired as a
        // host-simulated grenade (R27Gl40Round: 32 m/s with gravity, one bounce, burst), not a hitscan ray. The Charging
        // gesture breaks the gun open (support hand on the barrel, pushed down), the round (the Magazine/ part) is offered
        // below and pushed into the breech, and lifting the barrel shut is the rack (R27Gl40Break). AmmoFamily "grenades"
        // is a label: each launcher carries its own reloads like the SMAW (R24LanLoadout.LauncherReloads). Gl40's datums
        // are placeholders at scale 1 for the art agent's gl40_datums.py; while R27WeaponArtGate.StandInArt lends gl40 the
        // smaw art, Gl40StandIn's datums sit on the SMAW tube (scale 1.6, grip at z .534, muzzle .85).
        public static readonly SourceRifleDefinition Gl40=new SourceRifleDefinition("gl40",1,1,1f/1.5f,0,1f,
            new Float3(0f,-0.20f,0.16f),new Float3(0f,0.03f,0.16f),new Float3(0f,-0.02f,0.36f),
            "CALLIOPE","grenades",true,110,110,250,reloadScale:1f,handlePull:.06f,sourceManualControls:true,vrOpeningOnly:true);
        static readonly SourceRifleDefinition Gl40StandIn=new SourceRifleDefinition("gl40",1,1,1f/1.5f,0,1.6f,
            new Float3(0f,-0.15f,0.62f),new Float3(0f,0.045f,0.62f),new Float3(0f,-0.01f,0.76f),
            "CALLIOPE","grenades",true,110,110,250,handlePull:.06f,sourceManualControls:true,vrOpeningOnly:true);
        // 0.2.1 SCORCHLINE (assignment 8, campaign/speed/v021/beam/LOG.md): an original continuous heat lance. Holding the
        // trigger keeps one beam on (R23HandsWeapons.Scorch, V021ScorchBeam); the charge cell is the magazine (60 ticks =
        // 5 s at 1-star) and damage lands as fixed 12 Hz ticks through the normal accepted-shot path. Own art at scale 1
        // (tools/speed-weapons/scorch/build_scorch.py): the cell seats at (0,-.052,.128) under the receiver ahead of the
        // grip, offered straight below it; Charging is the lever knob on the left flank; reach 80 m.
        public static readonly SourceRifleDefinition Scorch=new SourceRifleDefinition("scorch",60,1,1f/12f,0,1f,
            new Float3(0f,-0.223f,0.128f),new Float3(0f,-0.052f,0.128f),new Float3(-0.04f,0.07f,0.15f),
            "SCORCHLINE","rifle",false,16,20,80,reloadScale:1f,sourceManualControls:true,vrOpeningOnly:true);
        // 0.4.0 SHIRT CANNON (THE PIT's shirtgun): the pump is its Bolt part, racked after every shirt; the gas bottle under the barrel
        // is the magazine. What leaves it is a rolled shirt (R33StageRound: 26 m/s, gravity), so MaximumRange is only a label.
        public static readonly SourceRifleDefinition Shirtgun=new SourceRifleDefinition("shirtgun",6,1,1f/1.4f,0,1f,
            new Float3(0f,-0.20f,0.244f),new Float3(0f,-0.0195f,0.244f),new Float3(0f,-0.02f,0.42f),
            "SHIRT CANNON","shells",true,18,18,70,reloadScale:1f,boltAction:true,sourceManualControls:true,vrOpeningOnly:true);
        // 0.4.0 RECORD SLINGER: a hand turntable. The stack of eight singles under the deck is the magazine, the pitch slider on its left side
        // is the handle. The records are R33StageRounds (38 m/s, straight, two ricochets, stay in the third wall); the range is only a label.
        public static readonly SourceRifleDefinition Slinger=new SourceRifleDefinition("records",8,1,1f/1.8f,0,1f,
            new Float3(0f,-0.20f,0.15f),new Float3(0f,0.014f,0.15f),new Float3(-0.1085f,0.069f,0.215f),
            "SLINGER","shells",true,45,45,120,reloadScale:1f,sourceManualControls:true,vrOpeningOnly:true);
        static SourceRifleDefinition ResolveCatalog6(string id)
        {return id=="drum45"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?Drum45StandIn:Drum45):id=="vec"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?VecStandIn:Vec):id=="hand50"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?Hand50StandIn:Hand50):id=="amr50"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?Amr50StandIn:Amr50):id=="hyper2"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?Hyper2StandIn:Hyper2):id=="pump12"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?Pump12StandIn:Pump12):id=="drum12"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?Drum12StandIn:Drum12):id=="xbow"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?XbowStandIn:Xbow):id=="lever"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?LeverStandIn:Lever):id=="gl40"?(Ashfall.Integration.Playable.HandsWeapons.R27WeaponArtGate.UsesStandIn(id)?Gl40StandIn:Gl40):id=="scorch"?Scorch:id=="shirtgun"?Shirtgun:id=="records"?Slinger:null;}
        static void AppendCatalog6(List<SourceRifleDefinition> profiles)
        {profiles.AddRange(new[]{Drum45,Vec,Hand50,Amr50,Hyper2,Pump12,Drum12,Xbow,Lever,Gl40,Scorch,Shirtgun,Slinger});}
        // Recoil/reticle presentation donor (R23WeaponFeedbackState throws for unknown ids).
        public static string FeedbackDonor(string id)
        {switch(id){case "drum45":return "akm";case "vec":return "mp9";case "hand50":case "records":return "1911";case "amr50":return "spr";case "hyper2":return "mk18";case "pump12":return "dt11";case "drum12":return "fal";case "xbow":case "lever":return "s85";case "gl40":case "shirtgun":return "dt11";case "scorch":return "wand";default:return id;}}
    }
}
