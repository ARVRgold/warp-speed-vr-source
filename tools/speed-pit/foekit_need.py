"""What FOES.md asks of every foe: 'attacks | other clips | points | bones'. An attack X needs tell_X and do_X, except the ones marked: '<x' only tell, '>x' only do."""
STANDARD = 'idle move spawn hurt stun taunt die'
NEED = dict(
    oddsock='leap | sleep | mouth |', binbelly='lob belly | | mouth |', brollybat='swoop | hang wake open | |', lockjaw='bite spit | shutidle peek | |', klepto='snatch | carry gloat | claws |',
    boxershorts='jab hook upper | guard | | gloveL gloveR', cartblanche='charge | run crash flail up | |', stompers='stomp kick | | | bootL bootR', moptop='whirl | whirl | |', jackrat='zap | pull | tail |', popstar='<inflate | | |',
    sircuddles='hug slam roll | squeeze split | |', bside='shriek | play hide hidden out | |', coatcheck='reach whip | drag panic | | hat', sucker='suck blow lash | suck choke | | hose0 hose7', baggageclaim='bite spray | | |', baggagecase='chomp | open shut | |',
    mamahoard='slamL slamR sweep throw vanspin bury | out soft_idle soft_move rush tangle | | clawL clawR shell lock0 lock1 lock2',
    sunnyside='flip | stuck sizzle | |', popper='pop | duck | slots |', knifeblock='fan stab | empty_move collect | | k0 k4', icescream='scoop howl | phase melt | |', hotdog='bite | half_move | | l0 l5', coldsnap='slam gust cubes | opened | |', icecube='leap | | |',
    nigiri='dash cut1 cut2 | parry reel | swordL swordR |', wokstar='cut1 cut2 cut3 wokspin throwwok | guard reel bow | |', calamari='ink | hidden peek look | |', tentacle='slap grab | rise sway cutoff | | t0 t9', silverservice='serve peck | guard bow | |', discjockey='slice scratch | roll flat | |',
    colonelkernel='whistle crop volley | panic | |', kernel=' | march run swell | |', hothead='breath tail | | |', wobble='gulp slapjelly | split | |', smoothie='vortex spit leg | | |', pinch='clamp snap flick | hold guard | |',
    cordonbleugh='spit throw rush | laugh hurtbig duckunder hatoff out | |', cb_arm='slam sweep throw | rise sway stuck cutoff | | a0 a7 a11',
    yesman='plane case | nod headless | | neck0 neck2 head', staplegator='snap staple | shutdown | |', copycat='pounce print | | |', groupie='grab | pose0 pose1 pose2 pose3 pose4 pose5 pose6 | |', spindoctor='needle | rewind | | disc', talkinghead='beamlow beamhigh | talk | |',
    tapeworm='web drop bite | ceil_idle ceil_move | |', loanshark='breach chomp | fin rise beached | |', boybanned='kick point | dance1 dance2 dance3 collapse reboot | |', mrtick='strike sweep | wind vanish appear | |', subwoofer='bark bite | inhale | |', bouncer='slam rope shieldrush | guard turn | |',
    levels='shoot | down rise up sink | |', ghostwriter='write stab | fade solid | |', cease='gavel stamp papers link | guard | |', desist='gavel stamp papers link | guard | |', hush='shush palm foam glide | kneel | |', bighush='swipeL swipeR clap swallow beam | open fall | | armL armR')


def need(id):
    """(clips, points, bones) that must be there."""
    a, c, p, b = [x.split() for x in NEED[id].split('|')] if id in NEED else ([], [], [], []); k = STANDARD.split(); k = [x for x in k if not (id == 'groupie' and x == 'move')]
    for x in a: k += ['tell_' + x[1:]] if x[0] == '<' else ['do_' + x[1:]] if x[0] == '>' else ['tell_' + x, 'do_' + x]
    return k + [x for x in c if x not in k], p, b
