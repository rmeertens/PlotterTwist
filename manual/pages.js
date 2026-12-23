// What is on every page of the manual. src = a step or scene of steps.py; the picture is that 3D model, seen from az / el.
// view box = [x, y, w, h] in % of the picture area. labels: at = part id or [x, y, z], d = where the label sits (px from there).
const PENS = {t0_pen: '#3b6fd6', t1_pen: '#3aa655', t2_pen: '#d6453b', t3_pen: '#33363d'};
const RIG = {rig_: '#a4abb6'};
export const FILES = {'01s': '01s_base_plate_split_…', '02s': '02s_card_module_split_…', '03s': '03s_hold_down_frame_split_…', '01': '01_base_plate', '02': '02_card_module', '03': '03_hold_down_frame', '04': '04_paint_module_5_jars', '04b': '04b_palette_module', '04c': '04c_palette_frame', '05': '05_bed_clip_print_4x',
  '06b': '06b_brush_dock_no_ledge', '07': '07_tool_cartridge', '08': '08_plunger_7mm_tool', '16': '16_pen_cartridge_9.5mm_direct', '18g': '18g_spring_pen_carriage_long_side_screws',
  '19f': '19f_spring_pen_swap_frame_long_pins_one_piece', '22d': '22d_tool_station_4_ports_v6_whole', '25d': '25d_acrylic_a4_plate_holder_embedded_print_2x',
  '22c': '22c_tool_station_4_ports_left_… and …_right_…', '22d half': '22d_tool_station_4_ports_v6_left_ports_1_2 and 22d_tool_station_4_ports_v6_right_ports_3_4'};
const HW = {jar: 'mini jam jar', mag6: 'magnet 6 × 2', mag12: 'magnet 12 × 3', magbar: 'magnet 25 × 8 × 2', m3x10: 'M3 × 10', m3x8: 'M3 × 8', g3x5: 'M3 × 5 set screw', g3x8: 'M3 × 8 set screw', nut3: 'M3 nut',
  nut5: 'M5 nut', m5x20: 'M5 × 20', pin0: 'steel pin 3 × 70', bearing0: 'LM3UU bearing', coil0: 'spring 5.5 × 17.5'};
export const hwName = k => HW[k].replaceAll(' × ', '\u00a0×\u00a0'); // sizes stay on one line

// Where to buy: [name, link id or address, note]. An id is an Amazon product; render.py also writes this list to shopping.json.
const uk = (name, id, note = '') => ({name, url: id.startsWith('http') ? id : 'https://www.amazon.co.uk/dp/' + id, note}), us = (name, id, note = '') => ({name, url: id.startsWith('http') ? id : 'https://www.amazon.com/dp/' + id, note});
export const SHOP = [
  {what: 'Magnet 12 × 3 mm', icon: 'mag12', for: [], need: [['', 'dock 4'], ['fixed', 'fixed pen 4 each'], ['brush', 'brush 4'], ['spring', 'spring pen 2 each']], uk: uk('Round magnets, 12 × 3 mm', 'B0GRSMD4GB', 'used in the original; check the size'), us: us('Boom, 50 magnets, N42', 'B075RCNTV6')},
  {what: 'M3 × 8, M3 × 10 and M3 nuts', icon: 'm3x10', for: [], need: [['', 'dock 3'], ['fixed', 'fixed pen 3 each'], ['brush', 'brush 2 nuts'], ['spring', 'spring pen 6 screws and 10 nuts each']], uk: uk('M3 set, 520 pieces', 'B0DHCR94ZG'), us: us('DOOARC M3/M4/M5 set, 1777 pieces', 'B0HCLB898L')},
  {what: 'Magnet 6 × 2 mm', icon: 'mag6', for: ['a5'], need: [['', 'bed 30'], ['pal', 'palette 14'], ['jars', 'jar tray 6']], uk: uk('Round magnets, 6 × 2 mm', 'B0GRSMD4GB', 'used in the original; check the size'), us: us('kkhouse, 100 magnets, N35', 'B096RFNYD9')},
  {what: 'Magnet 25 × 8 × 2 mm', icon: 'magbar', for: ['a4'], need: '28', uk: uk('Spider Magnetics, 5 magnets, N52', 'B00WGA4U08', 'buy 6 packs'), us: us('A-Rating, 10 magnets, N52', 'https://a-rating.com/product/neodymium-block-magnets-25-mm-long-8-mm-wide/', 'not on Amazon; buy 3 packs')},
  {what: 'Acrylic A4, 6 mm thick', icon: null, for: ['a4'], need: '1', uk: uk('CrestGlass, 297 × 210 × 6 mm', 'B00LHV83QE'), us: us('Yana, 6 mm, cut to size', 'B0F1DWRZCR', 'order 297 × 210 mm')},
  {what: 'M3 set screws, 5 and 8 mm', icon: 'g3x8', for: ['brush', 'spring'], need: [['brush', 'brush 1 of each'], ['spring', 'spring pen 4 of 5 mm each']], uk: uk('M3 set screws, 20 per size', 'B08G8KX5WT', 'choose M3x5 and M3x8, CupPoint'), us: us('M3 set screw set, 200 pieces', 'B07STW1PND')},
  {what: 'Mini jam jar, 34 mm wide at the bottom', icon: 'jar', for: ['jars'], need: '5', uk: uk('Bonne Maman 30 g, 15 jars', 'https://www.rattonpantry.co.uk/products/bonne-maman-strawberry-conserve-30g-mini-jams-6-12-24-pack', 'not found on Amazon'), us: us('Bonne Maman 1 oz, 15 jars', 'https://www.walmart.com/ip/Bonne-Maman-Mini-Preserves-Strawberry-1oz-Case-of-15/1631339048', 'not found on Amazon')},
  {what: 'Steel pin 3 × 70 mm', icon: 'pin0', for: ['spring'], need: '2 for each pen', uk: uk('Rod set, 100 mm long', 'B0DPKGXDH1', 'cut the 3 mm rods to 70 mm'), us: us('Metal shafts, 5 pieces', 'B0CNCJRZKX', 'choose 3 mm and 70 mm')},
  {what: 'LM3UU bearing', icon: 'bearing0', for: ['spring'], need: '4 for each pen', uk: uk('sourcing map, 6 bearings', 'B0DNSRWY3F', 'used in the original'), us: us('uxcell, 6 bearings', 'B0D9N8XCP8')},
  {what: 'Spring 5.5 × 17.5 mm', icon: 'coil0', for: ['spring'], need: '2 for each pen', uk: uk('Hilka spring set, 200 pieces', 'B00IJYC1DI', 'use the 5.6 × 17.5 size'), us: us('WMYCONGCONG spring set, 200 pieces', 'B0B9B925KD', 'use the 7/32″ × 11/16″ size')},
  {what: 'M5 × 20 screw', icon: 'm5x20', for: ['auto'], need: '4', uk: uk('A2 steel, 5 screws', 'B08KHMN2GL'), us: us('Glarks M3/M4/M5 set, 510 pieces', 'B08HHZHXTP', 'has the nuts too')},
  {what: 'M5 nut', icon: 'nut5', for: ['auto'], need: '4', uk: uk('A2 steel, 20 nuts', 'B0080VPFGA'), us: us('In the Glarks set', 'B08HHZHXTP')}];

const NOPAL = W => W.pal ? [] : ['palette', 'palframe', 'pb', 'pt', 'pf', 'sticker', ...(W.jars ? [] : ['bm4', 'bm5', 'bm6'])], TOOL = W => W.spring ? 'spring' : W.fixed ? 'fixed' : 'brush', WORD = W => W.tools === 1 && W.brush ? 'brush' : 'pen';
const SIZE = W => !W.a5 ? 'a4' : W.pal ? 'a5p' : W.jars && TOOL(W) !== 'spring' ? 'a5j' : 'a5', PENT = {tool_pen95: '#3b6fd6', tool_penswap: '#3b6fd6'}, BEDFIT = ['base', 'hl', 'hr', 'clip', 'carr'];
const ONE = W => W.one && !W.two, DIAG = W => ONE(W) ? 'corner to corner' : '';   // only the Ender 5 itself: its print area is 220 x 220
// when the Ender 5 stops being a 3D printer: at the plotter firmware, or else when the hotend comes off
const LAST = W => !W.stock ? 'step {firmware}' : !W.fw ? 'step {hotend}' : 'step {hotend}, or step {firmware} with the plotter firmware', RESUME = W => 'press Resume' + (!W.fw ? '' : W.stock ? ', or click the knob if you have the plotter firmware' : ' or click the knob');
export const PAGES = [
{id: 'cover', kind: 'cover', title: 'PlotterTwist', text: 'Turn an old Ender 5 into a machine that draws and paints',
  views: [{src: 'cover', box: [0, 0, 100, 100], az: 28, el: 27, zoom: 1.42, shift: [330, 215], tint: {...PENS, ...RIG, tool_pen: '#3aa655', dock: NEWC(), station: NEWC(), t0_fr: NEWC(), t2_fr: NEWC(), t3_fr: NEWC(), tool_fr: NEWC(), t0_carr: NEWC(), t2_carr: NEWC(), t3_carr: NEWC(), tool_carr: NEWC(), base: NEWC(), cardmod: NEWC(), frame: NEWC(), palette: NEWC(), palframe: NEWC(), clip: NEWC()}}]},

{id: 'choose', kind: 'choose', title: 'Choose your setup', text: 'Pick what you want from each row. You then know what to buy, what to print and which steps to follow.',
  live: 'Tap what you want to build. The manual then shows only the steps you need. You can tap more than one. One spring pen, swapped by hand, is picked for you, with the firmware your printer has.',
  rows: [{q: 'How big do you want to draw?', note: 'You can make both and swap them on the bed.', opts: [
      {k: 'a5', name: 'A5 card', text: 'A frame holds the card down. For pens and brushes.', print: '01, 02, 03, 05', steps: ['magnets-bed', 'base', 'modules', 'card'], view: {src: 'card', az: 30, el: 34, explode: 0, tint: {base: NEWC(), cardmod: NEWC(), frame: NEWC(), palette: NEWC(), palframe: NEWC(), clip: NEWC()}}},
      {k: 'a4', name: 'A4 sheet', text: 'Magnets hold the paper on an acrylic plate. For pens only.', print: '25d, 05', steps: ['a4'], view: {src: 'a4', az: 30, el: 34, explode: 0, tint: {hl: NEWC(), hr: NEWC(), clip: NEWC()}}}]},
    {q: 'What do you draw with?', note: 'Start with one spring pen. All three click onto the same dock.', opts: [
      {k: 'spring', name: 'Spring pen', text: 'For pens of 9, 9.5 or 10 mm. Springs press it down, and you tune the pressure.', print: '18g, 19f for each pen', steps: ['spring-carriage', 'spring-frame', 'spring-join'], view: {src: 'swap_join', az: 34, el: 16, explode: 0, tint: {penswap: '#3b6fd6', fr19: NEWC(), carr18: '#ffe08a'}}},
      {k: 'fixed', name: 'Fixed pen', text: 'The least to build. Nothing gives way, so you must calibrate the height precisely.', print: '16 for each pen', steps: ['pen'], view: {src: 'pen_cart', az: 38, el: 14, explode: 0, tint: {pen95: '#3b6fd6', pencart: NEWC()}}},
      {k: 'brush', name: 'Brush', text: 'Gravity presses it down. For A5 only.', print: '07, 08', steps: ['brush'], view: {src: 'click_brush', az: 38, el: 14, explode: 0, only: ['cart', 'plunger', 'brush'], tint: {cart: NEWC(), plunger: NEWC()}}}]},
    {q: 'Where is the paint?', note: 'Only for a brush. Both trays are optional.', opts: [
      {k: 'pal', name: 'Flat palette', text: 'Six colours on a sticker that you throw away.', print: '04b, 04c', view: {src: 'card', az: 30, el: 34, explode: 0, only: ['palette', 'palframe', 'sticker'], tint: {palette: NEWC(), palframe: NEWC()}}},
      {k: 'jars', name: 'Jam jars', text: 'A tray for five small jam jars.', print: '04', view: {src: 'card_jars', az: 30, el: 26, explode: 0, only: ['tray', 'jar'], tint: {tray: NEWC()}}},
      {k: 'none', name: 'No tray', text: 'You keep the paint next to the printer.', print: 'nothing extra', view: {src: 'click_brush', az: 38, el: 14, explode: 0, only: ['brush', 'plunger']}}]},
    {q: 'Who swaps the pens?', note: 'Start by hand. You can add the station later.', opts: [
      {k: 'hand', name: 'You, by hand', text: 'The printer waits while you click the next holder on.', print: 'nothing extra', view: {src: 'click', az: 42, el: 18, explode: .7, hide: ['cm'], noguides: 1, tint: {pen95: '#3b6fd6', pencart: NEWC(), dock: NEWC()}}},
      {k: 'st1', name: 'Station in one piece', text: 'For four spring pens. Works with any firmware, performs less well.', print: '22d', steps: ['station', 'load'], view: {src: 'parked', az: 150, el: 26, tint: {...PENS, ext: '#a4abb6', station: NEWC(), t0_fr: NEWC(), t1_fr: NEWC(), t2_fr: NEWC(), t3_fr: NEWC()}, fit: ['station', 't']}},
      {k: 'st2', name: 'Station in two pieces', text: 'For four spring pens. Performs better, needs the plotter firmware.', print: '22c', steps: ['station', 'load'], view: {src: 'parked2', az: 150, el: 26, tint: {...PENS, ext: '#a4abb6', station: NEWC(), t0_fr: NEWC(), t1_fr: NEWC(), t2_fr: NEWC(), t3_fr: NEWC()}, fit: ['station', 't']}}]},
    {q: 'Where do you print the parts?', note: 'A second 3D printer is optional.', opts: [
      {k: 'two', name: 'On a second printer', text: 'We recommend a Prusa CORE One+. Every part fits on it.', print: 'whenever you like', view: {src: 'printer2', az: 28, el: 16, tint: {prn_body: '#5a6070', prn_bed: '#ffc933'}}},
      {k: 'one', name: 'On the Ender 5 itself', text: 'Print everything before you convert it. For A5, use the split bed parts.', print: W => 'before ' + LAST(W), view: {src: 'cover', az: 28, el: 20, only: ['rig_', 'bed', 'glass'], line: .4, tint: RIG}}]},
    {q: 'How do you print the A5 bed parts?', note: 'Glued together, they work the same.', opts: [
      {k: 'whole', name: 'In one piece', text: 'Needs a print bed of 235 × 220 mm.', print: '01, 02, 03', view: {src: 'print_01', az: 30, el: 34, tint: {part: NEWC()}}},
      {k: 'split', name: 'Split, then glued', text: 'Eight pieces that fit on the Ender 5.', print: '01s, 02s, 03s', view: {src: 'print_01s', az: 30, el: 34, tint: {part: NEWC()}}}]},
    {q: 'Which firmware?', note: 'In yellow: what a pen reaches on A4. More on the next page.', opts: [
      {k: 'stock', name: 'Keep what it has', text: 'Start with this. You can install the other one later.', print: 'nothing extra', reach: [15, 234]},
      {k: 'fw', name: 'Plotter firmware', text: 'Stops faster and reaches further on A4, but cannot heat.', print: 'nothing extra', steps: ['firmware'], reach: [-5, 234]}]}]},

{id: 'firmware-choice', kind: 'compare', title: 'Do you want the plotter firmware?', text: 'It is optional. Homing, A5 cards, the queue, the control panel and the one-piece pen station work without it, and you can install it later.',
  cols: [{name: 'What you gain', list: [['Cancel stops at once', 'Without it, the printer first finishes the moves it already has. That takes a few seconds.'],
      ['The knob resumes a pause', 'Click it after a pen change or when the next card is in. Without it, you press Resume in the control panel.'],
      ['25 mm more reach to the left', 'On A4 the pen covers about 239 mm of the width. Without it, about 220 mm. A5 does not need it.'],
      ['You can use the two-piece pen station', 'It performs better, because a gap keeps the magnets of pens 2 and 3 apart, but the head has to reach X −18.75. The one-piece station stays between X 0 and 220.'],
      ['The heaters can never switch on', 'You can also unplug the temperature sensor with the hotend. Without it, the sensor must stay plugged in.']]},
    {name: 'What it costs', list: [['No more 3D printing', 'To print again you have to put a normal firmware and the hotend back. Get a copy of that firmware first.'],
      ['You have to flash the board', 'Some boards have no bootloader and need an extra programmer.'],
      ['Not for every Ender 5', 'The file is for the original one with the 8-bit board (1284p). If `M503` says `Z800`, you have to build it yourself.'],
      ['It resets the saved settings', 'Send `M503` first and keep the reply.']]}],
  foot: 'PlotterTwist first drew on TH3D firmware without these changes. It has not been tried on the firmware that Creality puts on the printer, so start with one simple drawing.'},

{id: 'hardware', kind: 'grid', title: 'What to buy', text: W => W.print ? 'Everyone needs the first box. Add the boxes for the choices you made.' : 'Everything for the setup you chose.', cols: 14,
  more: [{head: 'Everyone', span: 3, cells: [['mag12', 4], ['m3x10', 3]]}, {head: 'A5', for: 'a5', span: 3, cells: [['mag6', 30]]}, {head: 'A4', for: 'a4', span: 3, cells: [['magbar', 28]]},
    {head: 'Fixed pen, for each pen', for: 'fixed', span: 5, cells: [['mag12', 4], ['m3x10', 3], ['nut3', 3]]},
    {head: 'Brush', for: 'brush', span: 6, cells: [['mag12', 4], ['g3x8', 1], ['g3x5', 1], ['nut3', 2]]}, {head: 'Palette', for: 'pal', span: 2, cells: [['mag6', 14]]},
    {head: 'Jam jars', for: 'jars', span: 3, cells: [['jar', 5], ['mag6', W => W.pal && !W.print ? 3 : 6]]}, {head: 'Pen station', for: 'auto', span: 3, cells: [['m5x20', 4], ['nut5', 4]]},
    {head: 'Spring pen, for each pen', for: 'spring', span: 14, cells: [['pin0', 2], ['bearing0', 4], ['coil0', 2], ['m3x10', 2], ['m3x8', 4], ['g3x5', 4], ['nut3', 10], ['mag12', 2]]}],
  foot: W => ['You also need a 2.5 mm hex key and superglue.', (W.brush || W.spring) && `The ${W.brush && W.spring ? 'brush and the spring pen need' : W.brush ? 'brush needs' : 'spring pen needs'} a 1.5 mm hex key.`, W.auto && 'The pen station needs a 4 mm hex key.', W.a4 && 'A4 needs a 6 mm acrylic plate of 297 × 210 mm.'].filter(Boolean).join(' ')},

{id: 'shop', kind: 'shop', title: 'Where to buy', text: 'Suggestions on Amazon in the UK and the US. Any product of the same size works.',
  foot: 'Found on 22 December 2026. Only the size and the pack were compared, from the search results. Check both, and the price, before you order.'},

{id: 'print', kind: 'prints', title: 'What to print', text: 'Every part is shown the way it lies on the print bed. None of them needs supports.', cols: 14,
  more: [{head: 'Everyone', span: 4, cells: [['05', 4, 'on its side, PETG'], ['06b', 1, 'on its back']]}, {head: 'A5, in one piece', for: 'whole', span: 6, cells: [['01', 1, 'skirt off'], ['02', 1], ['03', 1, 'turn it over']]}, {head: 'A4', for: 'a4', span: 2, cells: [['25d', 2]]},
    {head: 'Fixed pen', for: 'fixed', span: 2, cells: [['16', 1, 'for each pen']]}, {head: 'Brush', for: 'brush', span: 4, cells: [['07', 1], ['08', 1, 'collar down']]}, {head: 'Palette', for: 'pal', span: 4, cells: [['04b', 1, DIAG], ['04c', 1, DIAG]]}, {head: 'Jam jars', for: 'jars', span: 2, cells: [['04', 1, W => ['PETG', DIAG(W)].filter(Boolean).join(', ')]]},
    {head: 'Spring pen', for: 'spring', span: 4, cells: [['18g', 1, 'for each pen'], ['19f', 1, 'for each pen']]}, {head: W => W.st1 && W.st2 ? 'Pen station: one of these' : 'Pen station', for: 'auto', span: 4, cells: W => [...(W.st1 ? [ONE(W) ? ['22d half', 1, 'both halves'] : ['22d', 1, 'in one piece']] : []), ...(W.st2 ? [['22c', 1, 'in two pieces']] : [])]},
    {head: 'A5, split', for: 'split', span: 6, cells: [['01s', 1, '4 pieces'], ['02s', 1, '2 pieces'], ['03s', 1, '2 pieces']]}],
  foot: W => [['', '0.2 mm layers, at least 4 walls, 15 to 20 % infill. Start with one clip and the dock, and check that they fit your printer.'],
    ['two', 'You do not need a second printer, but we recommend one: a Prusa CORE One+. Every part fits on its 250 × 220 mm bed.'],
    ['one', 'Print every part before ' + LAST(W) + '. After that the printer cannot print.' + (!W.a5 ? '' : W.split ? ' For A5, print the split parts 01s, 02s and 03s. The one-piece parts are wider than its 220 mm print area.' : ' Parts 01, 02 and 03 are wider than its 220 mm print area, so choose the split parts or have these printed on a bigger printer.') + (W.print ? ' Lay 04, 04b and 04c from corner to corner, and print 22d as its two halves.' : '')]]},

{id: 'join', for: 'split', title: 'Glue the split A5 parts together', text: 'Work on a flat surface with baking paper on it. Lay the pieces down the way they were printed and press them into each other from above. If they fit, take them apart, put superglue on the seams and press them together again.',
  views: [{src: 'join_base', box: [0, 0, 56, 100], az: 30, el: 36, pad: 1.06, tint: {p0: NEWC(), p1: '#ffe08a', p2: '#ffe08a', p3: NEWC()}, labels: [{at: 'p0', t: '01s', d: [-20, 10]}]},
    {src: 'join_card', box: [58, 0, 42, 49], az: 30, el: 36, pad: 1.06, tint: {p0: NEWC(), p1: '#ffe08a'}, labels: [{at: 'p1', t: '02s', d: [0, 0]}]},
    {src: 'join_frame', box: [58, 51, 42, 49], az: 30, el: 36, pad: 1.06, tint: {p0: NEWC(), p1: '#ffe08a'}, labels: [{at: [224, -140, 30], t: '03s', d: [50, 70]}]}],
  need: [], warn: 'Keep everything flat until the glue is dry. A step in the seam of 02s shows in the drawing, so sand it smooth.', note: 'From here on they are used like 01, 02 and 03. The pictures show the one-piece parts.'},

{id: 'magnets-bed', for: 'a5', part: 'Magnets', title: 'Glue the magnets in the bed parts', text: 'Glue one magnet of each pair. Let the second one snap onto it, then glue that one into the other part. This way every pair attracts.',
  views: [{src: 'magnets_bed', box: [0, 0, 100, 100], az: 32, el: 21, plain: true, corner: {frame: []}, guideFor: ['bm', 'cb', 'ct', 'fm'], arrows: false, tint: {base: NEWC(), cardmod: NEWC(), frame: NEWC()}, pad: 1.13, hide: NOPAL,
    labels: [{at: [227, 53, 134], t: '03', d: [40, 34]}, {at: [232, 60, 74], t: '02', d: [40, 34]}, {at: [235, 10, 3], t: '01', d: [40, 24]}, {at: 'fm0', t: '11×', d: [-80, 6], q: 1}, {at: 'ct0', t: '11×', d: [-80, 4], q: 1}, {at: 'cb3', t: '4×', d: [70, 50], q: 1}, {at: 'bm0', t: '4×', d: [-90, 40], q: 1}, {at: 'bm4', t: '3×', d: [-120, 60], q: 1, for: ['pal', 'jars']}]}],
  need: W => [['mag6', 30], ['mag6', 3, ['pal', 'jars'], W.pal && W.jars ? 'hold the palette or jar tray' : W.pal ? 'hold the palette' : 'hold the jar tray']], warn: 'Check every magnet before the glue sets. A turned magnet pushes the parts away from each other.'},

{id: 'magnets-tools', part: 'Magnets', title: W => { const a = ['dock', (W.brush || W.fixed) && 'holder', W.pal && 'palette', W.jars && 'jar tray'].filter(Boolean); return 'Glue the magnets in the ' + (a.length > 1 ? a.slice(0, -1).join(', ') + ' and ' : '') + a[a.length - 1]; },
  text: W => W.fixed || W.brush ? 'Glue one magnet of each pair. Let the second one snap onto it, then glue that one into the other part. This way every pair attracts.' : 'Glue four magnets into the pockets on the front of the dock. The spring pens get theirs in step {spring-frame}.',
  views: W => [...(W.pal ? [{src: 'magnets_palette', cap: 'pal', capTop: !W.jars, box: [0, 0, 56, W.jars ? 64 : 100], az: 34, el: 30, plain: true, arrows: false, corner: {palframe: []}, tint: {palette: NEWC(), palframe: NEWC()}, labels: [{at: 'palframe', t: '04c', d: [60, -130]}, {at: 'palette', t: '04b', d: [40, 130]}, {at: 'pf0', t: '4×', d: [-10, -100], q: 1}, {at: 'pt0', t: '4×', d: [-20, 90], q: 1}, {at: 'pb1', t: '3×', d: [-40, 80], q: 1}]}] : []),
    ...(W.jars ? [{src: 'magnets_tray', cap: 'jars', box: W.pal ? [0, 66, 56, 34] : [0, 0, 56, 100], az: 34, el: 16, plain: true, arrows: false, tint: {tray: NEWC()}, labels: [{at: 'tray', t: '04', d: [0, 0]}, {at: 'tb1', t: '3×', d: [-60, 40], q: 1}]}] : []),
    {src: W.brush ? 'magnets_head' : 'magnets_head16', box: W.pal || W.jars ? [56, 0, 44, 100] : [0, 0, 100, 100], az: 48, el: 22, plain: true, arrows: false, corner: {cart: [], pencart: []}, far_: {cart: 1.25, pencart: 1.25}, tint: {dock: NEWC(), cart: NEWC(), pencart: NEWC()}, ...(W.fixed || W.brush ? {} : {only: ['dock', 'dm']}),
      labels: [{at: [10, -5, 62], t: '06b', d: [-20, -90]}, {at: 'dm0', t: '4×', d: [50, 130], q: 1}, ...(W.fixed || W.brush ? [{at: [-14, -92, 56], t: W.fixed && W.brush ? '07 or 16' : W.brush ? '07' : '16', d: [-40, -70]}, {at: 'cm1', t: '4×', d: [20, 100], q: 1}] : [])]}],
  need: [['mag12', 4, '', 'for the dock'], ['mag12', 4, ['fixed', 'brush'], 'for each holder'], ['mag6', 11, 'pal', 'for the palette'], ['mag6', 3, 'jars', 'for the jar tray']], warn: 'Check every magnet before the glue sets.',
  note: W => W.fixed || W.brush ? [[['fixed', 'brush'], 'Match every holder to the same dock.'], ['spring', 'These get their magnets in step {spring-frame}.']] : []},

{id: 'firmware', for: 'fw', part: 'Printer', kind: 'list', title: 'Install the plotter firmware', text: 'This step is optional. Page “Do you want the plotter firmware?” lists what you gain and what it costs.',
  list: [['Save the old settings', 'Send `M503` to the printer and keep the reply. If it says `Z800`, do not use the ready-made file. Build it from the zip next to it.'],
    ['Flash the file', '`firmware/TH3DUF_R2_ender5_knobresume.hex`, with the Firmware Updater in OctoPrint or with `avrdude`. The steps are in `firmware/README.md`.'],
    ['Load the new settings', 'Send `M502` and then `M500`.'], ['Check it', 'Send `M105`. The answer should be `T:20.00 /0.00`.'],
    ['Switch the knob on', 'Add three short scripts to OctoPrint. They are in `firmware/README.md`, under `PEN_PLOTTER_KNOB_RESUME`.']],
  warn: [['one', 'Is this your only 3D printer? Print every part first. After this step it cannot print any more, until you put the old firmware and the hotend back.'], ['', 'This file is only for the original Ender 5 with the 8-bit board (1284p).']]},

{id: 'hotend', part: 'Printer', title: 'Take the hotend off', text: 'Switch the printer off and let it cool. Undo the four M3 screws, two for the fan shroud and two for the hotend. Tie the hotend out of the way.',
  views: [{src: 'hotend_off', box: [0, 0, 100, 100], az: -42, el: 14, reverse: 1, tint: {hotend: '#c3c9d2'}, corner: {hotend: [[0, 11, 14]]}, labels: [{at: [-7, -4.5, 39], t: 'two hex standoffs stay on', d: [40, -240], q: 1}, {at: [-15.6, -12, 16], t: 'wheel nut', d: [-90, 150], q: 1}]}],
  need: [['key', '2.5']], warn: [['stock', 'Leave the temperature sensor plugged in, or the printer stops with an error. Never heat the hotend while it hangs loose.']], note: 'The hotend is drawn as a sketch.'},

{id: 'dock', part: 'Printer', title: 'Bolt the dock on', text: 'The side marked BACK goes against the carriage. Its two sockets slip over the hex standoffs, and the open corner goes around the wheel nut.',
  views: [{src: 'dock', box: [0, 0, 100, 100], az: 40, el: 20, labels: [{at: [22, -58, 60], t: '06b', d: [50, -90]}, {at: [-7, -4.5, 39], t: '', d: [0, 0], bare: 1}]},
    {src: 'dock', box: [103.4, 27, 28.4, 34], az: 205, el: 18, explode: 0, only: ['dock'], inset: 1, pad: 1.15}, {src: 'dock', box: [103.4, 64, 28.4, 34], az: -12, el: 8, explode: 0, inset: 1, pad: 1.12}],
  need: [['m3x10', 3], ['key', '2.5']]},

{id: 'base', for: 'a5', part: 'Bed', title: 'Clip the base plate on', text: 'Lay the plate on the glass with its left and right edges level with the bed. Push on two clips per side, 75 and 145 mm from the front.',
  views: [{src: 'base_clips', box: [0, 0, 100, 100], az: 30, el: 32, pad: 1.1, labels: [{at: 'base', t: '01', d: [0, 0]}, {at: 'clip2', t: '05', d: [70, 40]}, {at: 'clip0', t: '05', d: [-70, -40]}]},
    {src: 'base_clips', box: [103.4, 40, 28.4, 36], az: 0, el: 0, explode: 0, only: ['bed', 'glass', 'base', 'clip2'], clip: [0, -1, 0, -75], box_: 1, box3: [[232, 75, -2], 15], inset: 1}],
  need: [], warn: 'Always push the plate against the same stop at the back. Then your calibration stays right.'},

{id: 'modules', for: 'a5', part: 'Bed', title: W => 'Drop the card holder ' + (W.pal && W.jars ? 'and paint tray ' : W.pal ? 'and palette ' : W.jars ? 'and jar tray ' : '') + 'in', text: W => W.pal || W.jars ? 'The large one goes at the back and the narrow one at the front. The magnets pull them into place.' : 'It goes at the back. The magnets pull it into place.',
  views: W => [...(W.pal || !W.jars ? [{src: 'modules', cap: 'pal', hide: NOPAL, box: [0, 0, W.pal && W.jars ? 49 : 100, 100], az: 30, el: 34, labels: [{at: [232, 200, 45], t: '02', d: [60, -30]}, ...(W.pal ? [{at: 'palette', t: '04b', d: [0, 0]}] : [])]}] : []),
    ...(W.jars ? [{src: 'modules_jars', cap: 'jars', box: W.pal ? [51, 0, 49, 100] : [0, 0, 100, 100], az: 30, el: 34, labels: [...(W.pal ? [] : [{at: [232, 200, 45], t: '02', d: [60, -30]}]), {at: 'tray', t: '04', d: [0, 0]}]}] : [])], need: []},

{id: 'card', for: 'a5', part: 'Bed', title: 'Lay the card in and close the frame', text: W => 'The card lies landscape in its pocket. The frame goes on top with its tab at the back.' + (W.pal ? ' A sticker and a small frame go on the palette, and each colour gets its own cell.' : '') + (W.jars ? ' The jars drop into their tray.' : ''),
  views: W => [...(W.pal || !W.jars ? [{src: 'card', cap: 'pal', hide: NOPAL, box: [0, 0, 100, 100], az: 30, el: 34, labels: [{at: [231, 200, 70], t: '03', d: [50, -40]}, {at: [222, 170, 33], t: 'A5 card', d: [90, 30], q: 1}, {at: [231, 0, 72], t: '04c', d: [60, 10], for: 'pal'}, {at: [40, 5, 33], t: 'sticker', d: [W.pal && W.jars ? 20 : -40, 130], q: 1, for: 'pal'}]}] : []),
    ...(W.jars ? [{src: 'card_jars', cap: 'jars', ...(W.pal ? {inset: 1, box: [103.4, W.spring ? 60 : 50, 28.4, 40]} : {box: [0, 0, 100, 100]}), az: 30, el: 34, labels: W.pal ? [] : [{at: [231, 200, 70], t: '03', d: [50, -40]}, {at: [222, 170, 33], t: 'A5 card', d: [90, 30], q: 1}, {at: [32, 10, 110], t: 'jam jars', d: [-30, 170], q: 1}]}] : [])],
  need: [], warn: W => W.jars && W.spring ? [['jars', 'Take the jars out before you draw with a spring pen. Its frame would hit them near the front of the card.']] : [], note: [['pal', 'Print the sticker from templates/<wbr>palette_stickers<wbr>_A4.pdf at 100 %.']]},

{id: 'a4', for: 'a4', part: 'Bed', title: W => W.a5 ? 'Or put the A4 plate on' : 'Put the A4 plate on', text: W => (W.a5 ? 'Two holders take the place of the base plate, and the four clips hold them.' : 'Lay the two holders on the glass, and push two clips per side over them.') + ' The acrylic plate lies between them. Magnets on top hold the paper down.',
  views: [{src: 'a4', box: [0, 0, 100, 100], az: 28, el: 32, pad: 1.16, arrowAt: .5, labels: [{at: [-34, 3, 45], t: '25d', d: [-30, 70]}, {at: [268, 3, 45], t: '25d', d: [60, 60]}, {at: [266, 60, 60], t: '6 mm acrylic, A4', d: [120, -20], q: 1}, {at: [266, 180, 87], t: 'paper', d: [90, 0], q: 1}]}],
  need: [['magbar', 28]], warn: [['stock', 'The head cannot go left of X 0. In the Settings tab, set the left edge of the printable area to 15 or more.']], note: 'Glue 14 magnets into the slots, all the same way up. Test the other 14 and mark the side that attracts. Then choose the A4 setup in the Settings tab.'},

{id: 'pen', for: 'fixed', part: 'Pen or brush', title: 'Put a pen in the fixed holder', text: 'Push the three nuts into the slots on the side. Slide the pen in from the top and tighten the three screws.',
  views: [{src: 'pen_cart', box: [0, 0, 100, 100], az: 38, el: 20, hide: ['cm'], far_: {pen95: .62}, guideFor: ['xn', 'xs'], lines: [[[16, -28, 142], [16, -28, 96]]], tint: {pen95: '#3b6fd6', pencart: NEWC()}, labels: [{at: [-20, -15, 56], t: '16', d: [-80, -40]}]},
    {src: 'pen_cart', box: [103.4, 56, 28.4, 44], az: 90, el: 0, explode: 0, hide: ['cm'], clip: [1, 0, 0, 0], noclip: ['pen95', 'x'], tint: {pen95: '#3b6fd6', pencart: NEWC()}, box3: [[0, -28, 38], 24], inset: 1}],
  need: [['m3x10', 3], ['nut3', 3], ['key', '2.5']], note: 'Pick the holder that matches your pen: 16 for 9.5 mm. For a 5 mm pen use 16b with M3 × 12 screws.'},

{id: 'brush', for: 'brush', part: 'Pen or brush', title: 'Put a brush in the floating holder', text: 'Put in the nuts, one from the top and one from below. Slide the brush in and tighten both set screws. Then drop the plunger into the holder.',
  views: [{src: 'plunger', box: [0, 0, 60, 100], az: -38, el: 16, far_: {brush: .55}, tint: {plunger: NEWC()}, guideFor: ['pn', 'pg'], lines: [[[-14, -28, 160], [-14, -28, 115]]], labels: [{at: [10, -28, 60], t: '08', d: [90, 20]}]},
    {src: 'brush_cart', box: [58, 0, 42, 100], az: 35, el: 16, hide: ['cm'], far_: {plunger: .8}, guideFor: ['zz'], lines: [[[18, -28, 195], [18, -28, 150]]], labels: [{at: [20, -14, 54], t: '07', d: [50, -60]}]}],
  need: [['nut3', 2], ['g3x8', 1], ['g3x5', 1], ['key', '1.5']], note: 'The brush must stick out at least 45 mm below the holder. The plunger moves up and down freely, so only its own weight presses on the card. Its width is on the collar.'},

{id: 'spring-carriage', for: 'spring', part: 'Upgrades', title: 'Spring pen: the carriage', text: 'Push four nuts in from the front, one in from below and one in from the top. Slide two bearings up into each hole and turn their set screws in from the sides until they just touch.',
  views: [{src: 'swap_carriage', box: [0, 0, 100, 100], az: 32, el: 18, pad: 1.16, tint: {carr18: NEWC()}, labels: [{at: [20, -24, 54], t: '18g', d: [90, -70]}]}],
  need: [['bearing0', 4], ['g3x5', 4], ['nut3', 6], ['key', '1.5']], warn: 'Do not tighten the bearing screws hard. A squeezed bearing jams.', note: 'This one is for 10 mm pens. For 9 or 9.5 mm, print the 18g file with that size in its name.'},

{id: 'spring-frame', for: 'spring', part: 'Upgrades', title: 'Spring pen: the frame', text: 'Push the four nuts in from the sides and start the four screws, but leave the holes for the pins open. Glue magnets into two of the four pockets, diagonally.',
  views: [{src: 'swap_frame', box: [0, 0, 62, 100], az: 34, el: 22, tint: {fr19: NEWC()}, hide: ['cm'], labels: [{at: [20, -16, 75], t: '19f', d: [60, -90]}]},
    {src: 'swap_frame', box: [62, 12, 38, 76], az: 205, el: 14, only: ['fr19', 'cm'], tint: {fr19: NEWC()}, inset: 1, arrows: false}],
  need: [['m3x8', 4], ['nut3', 4], ['mag12', 2], ['key', '2.5']], note: [['', 'Before you glue a magnet, let it snap onto its place on the dock. Then it attracts.'], ['', 'Use only two. With four, the station could not pull the pen off.']]},

{id: 'spring-join', for: 'spring', part: 'Upgrades', title: 'Spring pen: put it together', text: 'Stand the springs in the carriage, press them down a little and slide it in from the side. Drop the pins through and tighten their four screws. Then slide the pen in and tighten its two screws.',
  views: [{src: 'swap_join', box: [0, 0, 100, 100], az: 34, el: 20, far_: {penswap: .72, pin: .8, carr18: 1}, tint: {penswap: '#3b6fd6'}, hide: ['cm', 's_pen'], guideFor: ['carr18', 'pin'], lines: [[[22, -28, 205], [22, -28, 160]]], labels: [{at: [82, -30, 30], t: '18g', d: [50, 60]}, {at: [-22, -36, 72], t: '19f', d: [-90, 20]}, {at: 'spring1', t: 'springs', d: [100, -50], q: 1}, {at: 'pin0', t: 'pins', d: [-90, -30], q: 1}]},
    {src: 'swap_join', box: [103.4, 66, 28.4, 34], az: 34, el: 16, explode: 0, plain: true, tint: {penswap: '#3b6fd6', fr19: NEWC(), carr18: '#ffe08a'}, inset: 1}],
  need: [['pin0', 2], ['coil0', 2], ['m3x10', 2], ['key', '2.5']], note: 'The pen should spring back when you push the tip up.'},

{id: 'station', for: 'auto', part: 'Upgrades', title: 'Bolt the pen station on', text: W => 'It sits on the front top beam with its ridge in the slot. Slide the four nuts into the slot from the end of the beam, put the station on, and start the bolts.' + (!W.st2 ? '' : W.st1 ? ' Leave 7.75 mm between the halves of the two-piece station. That keeps the magnets of pens 2 and 3 apart.' : ' Leave 7.75 mm between the two halves. That keeps the magnets of pens 2 and 3 apart, so the pens swap better.'),
  views: W => [...(W.st1 ? [{src: 'station', cap: 'st1', capTop: 1, box: [0, 0, 100, W.st2 ? 49 : 100], az: -28, el: 30, far_: {m5n: .58}, tint: {ext: '#a4abb6'}, arrowAt: .5, labels: [{at: [229, -80, 80], t: '22d', d: [60, -30]}, {at: [-70, -70, 14], t: 'front beam', d: [-10, W.st2 ? 60 : 90], q: 1}]}] : []),
    ...(W.st2 ? [{src: 'station2', cap: 'st2', capTop: 1, box: [0, W.st1 ? 51 : 0, 100, W.st1 ? 49 : 100], az: -28, el: 30, far_: {m5n: .58}, tint: {ext: '#a4abb6'}, arrowAt: .5, labels: [{at: [-20, -80, 80], t: '22c left', d: [-110, -10]}, {at: [229, -80, 80], t: '22c right', d: [60, -30]}, {at: [100.6, -50, 113], t: '7.75 mm', d: [-50, W.st1 ? -30 : -70], q: 1}]}] : []),
    {src: 'station', box: [103.4, 66, 28.4, 34], az: -90, el: 0, explode: 0, plain: true, tint: {ext: '#a4abb6', station: NEWC(), m5: '#8f98a6'}, clip: [-1, 0, 0, -98], noclip: ['m5'], box3: [[98, -66, 10], 24], inset: 1, noguides: 1, only: ['ext', 'station', 'm5b1', 'm5n1']}],
  need: [['m5x20', 4], ['nut5', 4], ['key', '4']], note: 'The corner post closes the slot, so loosen the beam at one end to get the nuts in. Or use M5 drop-in T-nuts.'},

{id: 'click', part: 'Pen or brush', title: 'Click the holder onto the dock', text: W => 'The two cones line it up and the magnets hold it. ' + (W.hand ? 'Every holder clicks on the same way, so you can swap tools by hand.' : 'Try it by hand first. Later the printer does it for you.'),
  views: W => { const k = ['spring', 'fixed', 'brush'].filter(t => W[t]), w = 100 / k.length, V = {fixed: ['click', '16', [-20, -64, 56]], brush: ['click_brush', '07', [-14, -72, 56]], spring: ['click_spring', '19f', [-22, -64, 56]]};
    return k.map((t, i) => ({src: V[t][0], cap: t, box: [i * w, 0, w - 1, 100], az: 42, el: 18, pad: 1.1, hide: ['cm'], tint: {pen95: '#3b6fd6', penswap: '#3b6fd6', carr18: '#ffe08a'}, lines: k.length < 3 ? [[[24, -84, 2], [24, -34, 2]]] : [], labels: [...(i ? [] : [{at: [22, -13, 60], t: '06b', d: [40, -80]}]), {at: V[t][2], t: V[t][1], d: [-30, -70]}]})); }, need: [],
  warn: 'Take the holder off again before you home the printer.'},

{id: 'software', part: 'First drawing', kind: 'list', title: 'Connect the software', text: 'The control panel runs on your computer and talks to the printer through OctoPrint.',
  list: [['Connect the printer', 'Plug its USB cable into the computer that runs OctoPrint.'], ['Tell the panel where OctoPrint is', 'Make a file called `.secrets.env` with two lines: `OCTOPRINT_URL=…` and `OCTOPRINT_KEY=…`'],
    ['Start it', 'Run `python3 server.py` in the project folder.'], ['Open it', 'Go to `http://localhost:8765` in your browser.']], warn: 'Keep the .secrets.env file to yourself. It holds the key to your printer.'},

{id: 'home', part: 'First drawing', title: 'Home the printer without a holder', text: W => `To find its zero, the Ender 5 lifts the bed up towards the head and crushes a ${W.tools > 1 && W.brush ? 'pen or brush' : WORD(W)} that is still on it. Press Home all, wait until the bed drops, then click the holder on.`,
  views: W => [{src: `home_bad_${SIZE(W)}_${TOOL(W)}`, box: [0, 0, 49, 100], az: 24, el: 9, tint: {...PENT, tool_pencart: '#f4b6b3', tool_cart: '#f4b6b3', tool_fr19: '#f4b6b3'}, mark: 'no', lines: [[[117, -7, -75], [117, -7, -25]]], fit: [...BEDFIT, 'tool', 'bed'], pad: 1.12, shift: [0, -60]},
    {src: `home_good_${SIZE(W)}`, box: [51, 0, 49, 100], az: 24, el: 9, mark: 'yes', lines: [[[117, -7, -65], [117, -7, -15]]], fit: [...BEDFIT, 'dock', 'bed'], pad: 1.12, shift: [0, -60], like: 0}], need: []},

{id: 'calibrate', part: 'First drawing', title: W => `Tell it where the ${WORD(W)} is`, text: W => { const a5 = '3 mm inside the back left corner of the frame', a4 = 'in the middle of the sheet';
    return `Choose ${W.sizes > 1 ? 'A5 or A4' : W.a5 ? 'A5' : 'A4'} in the Settings tab. Move the ${WORD(W)} until it just touches the paper, ${W.sizes > 1 ? a5 + ' for A5 and ' + a4 + ' for A4' : W.a5 ? a5 : a4}. Then fill in the offset.`; },
  views: W => { const two = W.sizes > 1, t = TOOL(W), tint = {...PENT}, V = (z, y, h, p, r, lab) => [{src: `calibrate_${z}_${t}`, cap: z.slice(0, 2), box: [0, y, two ? 52 : 60, h], az: 24, el: 30, tint, fit: [...BEDFIT, 'tool']},
      {src: `calibrate_${z}_${t}`, box: two ? [55, y, 45, h - 1] : [64, 47, W.need ? 36 : 67.8, 53], az: 24, el: 38, inset: 1, tint, box3: [p, r], labels: [{at: [p[0], p[1], z === 'a4' ? 17.2 : 5.4], t: lab, d: [10, two ? 70 : 105], q: 1}]}];
    return [...(W.a5 ? V(W.brush ? 'a5p' : 'a5', 0, two ? 49 : 100, [19.5, 199.9, 9], 16, 'X 19.5  Y 199.9') : []), ...(W.a4 ? V('a4', two ? 51 : 0, two ? 49 : 100, [117.5, 107.5, 21], 16, 'X 117.5  Y 107.5') : [])]; },
  need: [], note: [['', 'Offset = printer position (send M114) minus the position of that point:'], ['a5', 'X 19.5, Y 199.9, Z 5'], ['a4', 'X 117.5, Y 107.5, Z 17.1'], ['', 'Afterwards, draw the outline from the Settings tab and check that it stays on the paper.']],
  warn: [['fixed', 'Get Z right to 0.1 mm. This holder does not give way.']]},

{id: 'pressure', part: 'First drawing', kind: 'cols', title: 'Set the pressure', text: 'The pen-down depth in the Settings tab is how far the head goes on after the tip touches the paper. The right depth depends on your holder.',
  cols: [{for: 'spring', name: 'Spring pen', big: '1 to 3 mm', text: 'The deeper it goes, the harder the springs press. Start at 1 mm and go deeper until the line is even.', view: {src: 'press_spring', tint: {penswap: '#3b6fd6', fr19: NEWC(), carr18: '#ffe08a'}, lines: [[[24, -28, 106], [24, -28, 68]]]}},
    {for: 'fixed', name: 'Fixed pen', big: '0.2 to 0.5 mm', text: 'Nothing gives way, so every tenth of a millimetre counts. Calibrate the height precisely, and again each time you change the pen. The standard depth of 1 mm is too much.', view: {src: 'press_fixed', tint: {pen95: '#3b6fd6', pencart: NEWC()}}},
    {for: 'brush', name: 'Brush', big: '1 mm', text: 'The plunger floats, so gravity sets the pressure and not the depth. For more pressure, put M8 nuts on the collar.', view: {src: 'press_brush', tint: {cart: NEWC(), plunger: '#ffe08a'}, lines: [[[22, -28, 118], [22, -28, 78]]]}}]},

{id: 'load', for: 'auto', part: 'Upgrades', title: 'Line the station up and load it', text: W => (W.st1 ? (W.st2 ? 'One piece: put' : 'Put') + ' a pen on the head and move it to X 81.25, Y 0. Slide the station until the pen drops into port 2, then tighten the bolts. ' : '') + (W.st2 ? (W.st1 ? 'Two pieces: slide the left half until the pen drops into port 2 at X 60.75, and' : 'Put a pen on the head and move it to X 60.75, Y 0. Slide the left half until the pen drops into port 2. Then do') + ' the right half with port 3 at X 140.5. ' : '') + 'Load the other ports by hand.',
  views: W => [['st1', '', 'X 81.25', 81.25], ['st2', '2', 'X 60.75', 60.75]].filter(([k]) => W[k]).flatMap(([k, q, t, x], i, a) => { const w = 100 / a.length; return [
    {src: 'align' + q, cap: k, hide: ['head_carriage'], box: [i * w, 0, w - 1, 50], az: 150, el: 28, tint: {head_pen: '#3aa655', ext: '#a4abb6'}, fit: ['station', 'head'], labels: [{at: [x, 0, 63], t, d: [a.length > 1 ? -90 : -130, -20], q: 1}]},
    {src: 'parked' + q, box: [i * w, 50, w - 1, 50], az: 150, el: 28, tint: {...PENS, ext: '#a4abb6'}, fit: ['station', 't']}]; }),
  need: [], warn: [['a4', 'The parked pens hang over the front of the sheet. Set the printable area to Y 40 or more.'], ['pal', 'Take the parked pens out before you paint.'], ['jars', 'Never have the jars on the bed while pens are parked. They would hit each other.']], note: [['st1', 'In the Tools tab, choose “4 ports v6, entrances inside”.'], ['st2', 'In the Tools tab, choose “4 ports v5, halves 7.75 mm apart”, and let the head reach X from −18.75 to 220.'], ['', 'Then set every port there. It must be right to 0.25 mm. TOOL_POSITIONS.md shows how.']]},

{id: 'draw', part: 'First drawing', title: W => 'Draw your first ' + (W.a5 ? 'card' : 'sheet'), text: 'Choose a design, press Save & generate, and then Draw.',
  views: W => [{src: `draw_${SIZE(W)}_${TOOL(W) === 'spring' && !W.hand ? W.st2 && !W.st1 ? 'auto2' : 'auto' : TOOL(W)}`, box: [0, 0, 100, 100], az: 24, el: 33, tint: {tool_pen95: '#1d4ed8', tool_penswap: '#1d4ed8', t0_penswap: '#2b2d33', t2_penswap: '#3aa655', t3_penswap: '#d64545', tool_pencart: NEWC(), tool_cart: NEWC(), tool_fr19: NEWC(), dock: NEWC()}, fit: [...BEDFIT, 'tool']}],
  need: [], note: W => [['brush', 'Use the Brush tree tab. The printer waits while you load the brush with paint, then press Resume. It does not dip by itself yet.'], ['hand', 'With several colours, the printer waits at each change. Click the next pen on, then ' + RESUME(W) + '.'], ['auto', 'With several colours, the printer takes each pen from its own port.'], ['', 'For several drawings, add them to the queue. Lay in new paper, then ' + RESUME(W) + '.']]},
];
function NEWC() { return '#ffc933'; }
export const TAG = {'': 'Everyone', a5: 'A5', a4: 'A4', fixed: 'Fixed pen', brush: 'Brush', spring: 'Spring pen', auto: 'Pen station', st1: 'Station, one piece', st2: 'Station, two pieces', hand: 'By hand', pal: 'Palette', jars: 'Jam jars', none: 'No tray', one: 'Ender 5', two: 'Second printer', whole: 'One piece', split: 'Split', stock: 'Own firmware', fw: 'Plotter firmware'};
export const KEYS = ['a5', 'a4', 'spring', 'fixed', 'brush', 'pal', 'jars', 'none', 'hand', 'st1', 'st2', 'two', 'one', 'whole', 'split', 'stock', 'fw'];  // the choices, in the order of the page
let n = 0; for (const p of PAGES) if (p.part) p.n = ++n;
export const stepNo = id => PAGES.find(p => p.id === id).n;
// W says what is shown: {a5, a4, fixed, brush, spring, hand, st1, st2, auto (a station, either one): true or false, pal, jars, none, one, two, whole, split, stock (keeps its firmware), fw (the plotter firmware), tools, sizes, paints: how many, print}. A field may be a function of W; anything with `for` belongs to that choice.
export const forW = (f, W) => !f?.length || [].concat(f).some(k => W[k]);
export function resolve(x, W) { if (typeof x === 'function') return resolve(x(W), W); if (typeof x === 'string') return x.replace(/\{([\w-]+)\}/g, (_, id) => stepNo(id));
  if (Array.isArray(x)) return x.map(y => resolve(y, W)); return x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, resolve(v, W)])) : x; }
// the name of a choice, if the page also shows the other ones
export const tagOf = (f, W) => { const k = [].concat(f || []).filter(k => W[k]); if (!k.length) return ''; const many = k.some(q => ['a5', 'a4'].includes(q) ? W.sizes > 1 : ['fixed', 'brush', 'spring'].includes(q) ? W.tools > 1 : ['pal', 'jars', 'none'].includes(q) ? W.paints > 1 || W.tools > 1 : ['one', 'two'].includes(q) ? W.one && W.two : ['whole', 'split'].includes(q) ? W.whole && W.split : ['stock', 'fw'].includes(q) ? W.stock && W.fw : ['st1', 'st2'].includes(q) ? W.st1 && W.st2 : W.hand && W.auto); return many ? k.map(q => TAG[q]).join(', ') : ''; };
// [6, 7, 8, 12] -> '6 to 8 and 12'
export function ranges(ids) { const a = ids.map(stepNo).sort((x, y) => x - y), o = []; for (const x of a) { const l = o[o.length - 1]; if (l && l[1] === x - 1) l[1] = x; else o.push([x, x]); }
  const t = o.map(([x, y]) => x === y ? '' + x : y === x + 1 ? x + ', ' + y : x + ' to ' + y); return t.length > 1 ? t.slice(0, -1).join(', ') + ' and ' + t[t.length - 1] : t[0]; }
