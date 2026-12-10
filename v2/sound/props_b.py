"""Spot foley for B. Real adhesive pulls, impacts/cloth and pitched prop contacts."""
TAPE_CLIPS={'tapePick':(.27,.61),'tapeTug':(2.20,2.62),'tapeSkid':(3.65,4.12),'tapeTear':(4.56,4.89),'tapeRoll':(7.74,8.20),'tapeFlutter':(8.62,9.52),'tapeTab':(10.83,11.05)}
def e(n,rate,cut,db=0,d=0,rev=False):return (n,rate,cut[0],cut[1],db,d,rev)
B_PRESETS={
 'fingernail_edge':[e('tapePick',1.15,(400,8500)),e('bookFlip3',1.6,(1700,6800),-14,.03)],
 'no_grip':[e('tapeSkid',1.21,(900,6500)),e('cloth3',1.28,(800,5700),-12,.04)],
 'mug_set':[e('metalPot3',1.02,(330,8900)),e('bookPlace3',.94,(90,950),-3,.008)],
 'scrape_rewind':[e('tapeTug',1.3,(450,7000)),e('tapePick',.88,(1300,5300),-7,.16)],
 'machine_bolt':[e('metalLatch',.78,(170,7200)),e('beltHandle1',1.3,(750,6800),-5,.09)],
 'roller_engage':[e('creak1',.72,(210,4400)),e('metalClick',1.37,(500,6900),-5,.055),e('tapeRoll',.96,(510,7600),-4,.18)],
 'tape_first_pull':[e('tapeTug',.81,(220,8100)),e('tapeFlutter',1.14,(1100,6800),-6,.08)],
 'cardboard_fold':[e('bookClose',.80,(95,4000)),e('clothBelt2',1.34,(390,6500),-4,.09)],
 'tape_wrap':[e('tapeFlutter',.80,(300,7700)),e('tapeTug',1.28,(900,8300),-5,.13)],
 'damp_sock':[e('cloth4',.74,(175,3300)),e('dropLeather',.91,(65,720),-2,.045)],
 'peg_spring':[e('beltHandle2',1.52,(260,5500)),e('metalClick',1.81,(2100,8000),-6,.042)],
 'tug_door':[e('tapeTear',.67,(210,6200)),e('doorOpen_1',1.09,(300,3800),-6,.07)],
 'latch_down':[e('metalLatch',.85,(220,6400)),e('doorClose_3',.82,(65,1950),-5,.025)],
 'rollers_stutter':[e('creak2',1.12,(290,7300)),e('tapeRoll',1.04,(950,7200),-6,.044),e('metalClick',1.45,(650,4900),-7,.19)],
 'room_pop':[e('bookClose',.56,(50,2900)),e('tapeTug',.83,(510,7600),-3,.062)],
 'flaps_four':[e('bookPlace3',.91,(95,4200)),e('bookPlace2',1.1,(250,3800),-3,.10),e('bookPlace1',1.3,(300,5200),-5,.19)],
 'window_skim':[e('drawKnife3',1.25,(350,3800)),e('tapeSkid',.95,(1350,7200),-3,.04)],
 'neighbor_hook':[e('metalClick',.81,(330,6600)),e('tapeTear',1.05,(750,7500),-4,.025)],
 'package_speeds':[e('tapeFlutter',.70,(220,5900)),e('footstep06',.46,(55,380),-3,.11),e('tapeTug',1.2,(450,7900),-6,.24)],
 'store_sign':[e('metalPot1',1.55,(480,5200)),e('metalClick',1.88,(800,7400),-9,.11)],
 'store_flaps':[e('doorClose_2',.71,(42,1700)),e('tapeRoll',.7,(550,5400),-5,.09)],
 'conveyor':[e('creak3',.47,(100,2400)),e('tapeFlutter',.65,(1350,7600),-4,.09),e('metalLatch',1.1,(400,6900),-11,.23)],
 'coin_total':[e('handleCoins',1.17,(250,9750)),e('metalPot3',1.77,(1300,7200),-7,.12)],
 'carton_crash':[e('doorClose_4',.61,(45,2900)),e('dropLeather',.66,(64,900),-2,.037),e('bookClose',.90,(550,5100),-7,.09)],
 'spool_brake':[e('tapeFlutter',.63,(330,6600)),e('creak2',.83,(120,3700),-5,.035)],
 'tab_fold':[e('tapeTear',1.17,(580,8500)),e('bookFlip2',1.46,(1100,6000),-10,.033)],
 'tab_catch':[e('tapeTab',1.12,(330,9300)),e('tapePick',1.85,(700,8000),-10,.04)],
 'mug_clink':[e('metalPot3',1.25,(350,7800)),e('beltHandle1',1.55,(1100,4500),-13,.08)],
 'sticker_slap':[e('tapeTug',1.6,(300,6400)),e('bookPlace1',1.57,(140,1400),-5,.013)]}
B_PRESETS.update({
 'rack_rattle':[e('metalLatch',.91,(230,5600)),e('metalPot2',1.3,(750,5600),-6,.09)],
 'wet_drop':[e('metalPot3',1.82,(720,4000),-8,0),e('tapeTab',1.72,(800,6800),-5,.021)],
 'pipe_ticks':[e('metalPot1',.92,(300,3700)),e('metalPot1',1.13,(580,4900),-6,.12)],
 'door_bell':[e('metalPot3',1.63,(600,6000)),e('metalPot1',1.97,(600,6600),-4,.10)],
 'three_steps':[e('dropLeather',.97,(100,3300)),e('bookPlace1',.84,(70,3700),-2,.13),e('bookClose',.52,(52,2100),-4,.26)]})
# R2: the R1 render introduced a real mug flight inside the carton. A filtered ceramic contact
# is partially swallowed by cardboard / leather thud, instead of a second bare metal chop.
B_PRESETS['cup_drop_inside']=[e('metalPot3',.94,(300,2350),-4,0),e('dropLeather',.83,(55,1450),-1,.008),e('bookClose',1.22,(360,3300),-8,.086)]
