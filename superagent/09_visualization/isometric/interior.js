import * as T from "three";
import { makeChair, makeDesk, makeCharacter } from "assets";
import { applyPose, makeMover } from "animation";

const ink = 0x27272a, iron = 0x474647, white = 0xedeae2, wall = 0xe4dfd5;
const oak = 0xcaa478, birch = 0xe2c296;
const halfTurn = Math.PI, quarter = halfTurn / 2;
const cube = new T.BoxGeometry(), ball = new T.SphereGeometry(1, 12, 8);
const drum = new T.CylinderGeometry(1, 1, 1, 18);
const materials = new Map();
const models = new Map();

export async function prepareModels(files) {
  if (!Object.keys(files).length) return;
  const { GLTFLoader } = await import("gltf");
  const loader = new GLTFLoader();
  // Decode embedded WebP images via <img>. ImageBitmapLoader would fetch blob URLs.
  loader.register(parser => {
    parser.textureLoader = new T.TextureLoader();
    return {name:"previewImages"};
  });
  await Promise.all(Object.entries(files).map(async ([kind, file]) => {
    const bytes = Uint8Array.from(atob(file.data), ch => ch.charCodeAt(0));
    const {scene} = await loader.parseAsync(bytes.buffer, "");
    const bounds = new T.Box3().setFromObject(scene);
    const size = bounds.getSize(new T.Vector3());
    const center = bounds.getCenter(new T.Vector3());
    scene.position.set(-center.x,-bounds.min.y,-center.z);
    scene.traverse(part => {
      if (!part.isMesh) return;
      if (!part.material.map) throw new Error(file.name + " · doku eksik");
      part.castShadow = part.receiveShadow = true;
    });
    models.set(kind,{scene,size});
  }));
}

export function placeModel(parent, kind, axis, length) {
  const {scene,size} = models.get(kind);
  const holder = group(parent,0,0);
  holder.name = kind;
  holder.add(scene.clone());
  holder.scale.setScalar(length/size[axis]);
  return holder;
}

function mesh(parent, geometry, color, x, y, z, w, h, d) {
  if (!materials.has(color)) {
    materials.set(color, color.isMaterial ? color : new T.MeshStandardMaterial({color}));
  }
  const item = new T.Mesh(geometry, materials.get(color));
  item.position.set(x, y, z);
  item.scale.set(w, h, d);
  item.castShadow = item.receiveShadow = !item.material.transparent;
  parent.add(item);
  return item;
}

function box(parent, x, y, z, w, h, d, color) {
  return mesh(parent, cube, color, x, y, z, w, h, d);
}

function cylinder(parent, x, y, z, radius, height, color) {
  return mesh(parent, drum, color, x, y, z, radius, height, radius);
}

function group(parent, x, z, angle = 0) {
  const g = new T.Group();
  g.position.set(x, 0, z);
  g.rotation.y = angle;
  parent.add(g);
  return g;
}

function texture(paint) {
  const canvas = document.createElement("canvas");
  canvas.width = 512;
  canvas.height = 256;
  paint(canvas.getContext("2d"));
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  return map;
}

const shade = new T.MeshBasicMaterial({
  transparent: true, depthWrite: false,
  map: texture(c => {
    c.scale(2, 1);
    const gradient = c.createRadialGradient(128,128,0,128,128,128);
    gradient.addColorStop(0, "#25191388");
    gradient.addColorStop(0.5, "#25191346");
    gradient.addColorStop(1, "#25191300");
    c.fillStyle = gradient;
    c.fillRect(0,0,256,256);
  })
});
const plane = new T.PlaneGeometry();
function shadow(parent, x, z, w, d, y = .014) {
  mesh(parent, plane, shade, x, y, z, w, d, 1).rotation.x = -quarter;
}

const glass = new T.MeshPhongMaterial({
  color: 0xb8dce1, transparent: true, opacity: .16, depthWrite: false,
  side: T.DoubleSide, shininess: 95
});
const skyline = new T.MeshBasicMaterial({map: texture(c => {
  const sky = c.createLinearGradient(0,0,0,256);
  sky.addColorStop(0, "#dbe8ef");
  sky.addColorStop(1, "#fffaf4");
  c.fillStyle = sky;
  c.fillRect(0,0,512,256);
  for (let i=0; i<18; i++) {
    const top = 96 + Math.sin(i*33)*44 + (i%4)*18;
    c.fillStyle = ["#c7d3dc", "#bccbd3", "#d8dce0"][i%3];
    c.fillRect(i*30,top,28,180);
    c.fillStyle = "#e9eded";
    for (let y=top+6; y<256; y+=7) c.fillRect(i*30+4, y, 19, 2);
  }
})});

function windowBay(g, x, width) {
  box(g,x,.35,0,width,.7,.18,wall);
  box(g,x,3.02,0,width,.38,.18,wall);
  box(g,x,1.77,0,width,2.14,.04,skyline);
  for (let i=0; i<=4; i++) {
    box(g,x-width/2+width*i/4,1.77,.045,.065,2.15,.14,iron);
  }
  for (const y of [.7,2.82]) box(g,x,y,.06,width,.085,.27,white);
}

function shell(g) {
  box(g,0,-.17,0,20.14,.24,21.74,0xaaa7a2);
  box(g,0,-.06,0,20.18,.11,21.78,ink);
  const concrete = new T.MeshStandardMaterial({map: texture(c => {
    c.fillStyle = "#c4bfb6";
    c.fillRect(0,0,512,256);
    for (let i=1; i<=17000; i++) {
      c.fillStyle = i%2 ? "#ffffff11" : "#4333280c";
      c.fillRect((i*137.57)%512, 128+128*Math.sin(i*67), 2, 1);
    }
  })});
  box(g,0,-.025,0,20,.05,21.6,concrete);
  const left = group(g,-10,0,quarter);
  const back = group(g,0,-10.8);
  box(left,2.55,1.6,0,16.5,3.2,.18,wall);
  windowBay(left,-8.25,5.1);
  for (const x of [-7.5,-2.5,2.5,7.5]) {
    windowBay(back,x,4.72);
    box(back,x-2.5,1.6,0,.32,3.2,.43,wall);
  }
  for (const [side,w] of [[back,20.2],[left,21.8]]) {
    box(side,0,3.23,0,w,.085,.24,0x141414);
    box(side,0,.07,.105,w,.14,.055,iron);
    shadow(side,0,.48,w-.4,.94);
  }
}

function plant(parent, x, z, scale = 1, height = 0) {
  const pot = group(parent,x,z);
  pot.position.y = height;
  pot.scale.setScalar(scale);
  if (models.has("plant")) {
    placeModel(pot,"plant","y",1.25);
    shadow(pot,0,0,1.6,1.6);
    return;
  }
  cylinder(pot,0,.275,0,.29,.55,0xe4ddd2);
  cylinder(pot,0,.55,0,.265,.035,0x47362b);
  shadow(pot,0,0,1.6,1.6);
  for (let i=0; i<21; i++) {
    const branch = group(pot,0,0,i*2.4+x);
    const y = .68 + i*.037;
    cylinder(branch,0,y/2+.25,0,.012,y-.5,0x41562f);
    mesh(branch,ball,[0x376239,0x64823a,0x284d31,0x86a348][i%4],
      .22,y,0,.32,.049,.117).rotation.z = .13+i*.042;
  }
}

function chair(parent, x, z, angle) {
  const g = group(parent,x,z,angle);
  if (models.has("chair")) {
    placeModel(g,"chair","y",1.05);
    shadow(g,0,0,1.5,1.4);
    return g;
  }
  const seat = makeChair(g,[0,.6]);
  for (const part of seat.children) part.material.color.set(iron);
  for (const dx of [-.28,.28]) {
    box(g,dx,.63,0,.055,.046,.31,ink);
    box(g,dx,.53,-.06,.032,.2,.038,ink);
  }
  for (let i=0; i<5; i++) {
    const foot = group(g,0,0,i*halfTurn*.4);
    box(foot,.15,.065,0,.3,.045,.044,ink);
    cylinder(foot,.28,.04,0,.038,.075,ink);
  }
  shadow(g,0,0,1.5,1.4);
  return g;
}

const screens = [0x536396,0x29767e,0x956398,0x293741].map(color =>
  new T.MeshBasicMaterial({map:texture(c => {
    c.fillStyle = "#e8eaf5";
    c.fillRect(0,0,512,256);
    c.fillStyle = "#" + color.toString(16);
    c.fillRect(0,0,115,256);
    c.fillRect(136,28,350,107);
    for (let i=0; i<8; i++) c.fillRect(140+i*44,155,30,40+(i*17)%50);
  })}));

function station(parent, x, side, index) {
  const g = group(parent,x,0,side>0 ? halfTurn : 0);
  if (models.has("desk")) {
    const desk = placeModel(g,"desk","x",1.56);
    desk.position.z = -.41;
    desk.scale.y = .75/models.get("desk").size.y;
    const monitor = placeModel(g,"monitor","x",.65);
    monitor.position.set(0,.75,-.26);
    monitor.rotation.y = halfTurn;
    box(g,0,.762,-.557,.415,.023,.14,iron);
    return chair(g,0,-1.11,0);
  }
  const desk = makeDesk(g,[0,-.41]);
  const [top,...parts] = desk.children;
  top.material.color.set(birch);
  parts.forEach(part => part.material.color.set(iron));
  box(desk,0,1.07,.237,.566,.33,.008,screens[index%4]);
  box(desk,.345,.776,-.096,.075,.035,.11,white);
  cylinder(desk,-.49,.82,-.12,.063,.14,index%2 ? white : 0x84564a);
  cylinder(desk,-.49,.893,-.12,.051,.008,ink);
  if (index%2) box(desk,.54,.773,.09,.26,.035,.35,white).rotation.y = .15;
  return chair(g,0,-1.11,0);
}

function island(g, x, z, count, orientation, places) {
  const bank = group(g,x,z,orientation);
  const width = count*1.6;
  shadow(bank,0,0,width*1.4,3.8);
  box(bank,0,.975,0,width,.47,.044,0xb9b3a6);
  for (let i=0; i<count; i++) {
    const offset = i*1.6-width/2+.8;
    for (const side of [-1,1]) places.push(station(bank,offset,side,places.length));
    if (i) plant(bank,offset-.8,0,.39,.955);
  }
  for (const dx of [-width/2+.18,width/2-.18]) {
    box(bank,dx,.345,0,.32,.69,1.47,0xd4cabb);
  }
}

function glazing(parent, x, z, angle, width, panels) {
  const g = group(parent,x,z,angle);
  for (const y of [.035,3.12]) box(g,0,y,0,width,.08,.082,ink);
  for (let i=0; i<=panels; i++) {
    const px = width*(i/panels-.5);
    box(g,px,1.57,0,.058,3.14,.074,ink);
    if (i<panels) box(g,px+width/panels/2,1.58,0,width/panels,3,.02,glass);
  }
  box(g,width/2-.16,1.2,.06,.037,.64,.04,iron);
}

function meeting(parent, z, width, first) {
  const room = group(parent,-7.67,z);
  const edge = width/2;
  glazing(room,2.34,0,quarter,width,4);
  if (first) glazing(room,0,edge,0,4.68,3);
  box(room,0,1.57,-edge,4.68,3.14,.105,wall);
  box(room,0,3.15,-edge,4.76,.072,.135,ink);
  box(room,0,1.59,-edge+.075,1.83,.99,.078,ink);
  box(room,0,.744,0,1.24,.088,width-.94,birch);
  shadow(room,0,0,3.9,width);
  for (const dz of [-edge+.9,edge-.9]) {
    box(room,0,.37,dz,.91,.74,.089,iron);
    cylinder(room,0,2.67,dz,.015,1.07,ink);
    mesh(room,ball,0xba8e69,0,2.14,dz,.285,.23,.285);
    cylinder(room,0,2.055,dz,.265,.042,0xffe7ae);
  }
  const seats = [];
  for (const side of [1,-1]) {
    for (let i=-1; i<=1; i++) seats.push(chair(room,side*.91,i*(edge-.92),-side*quarter));
  }
  box(room,0,.81,.15,.32,.035,.43,white).rotation.y = -.18;
  return seats;
}

function cabinet(parent, x, z, angle, length, height = 1.05) {
  const g = group(parent,x,z,angle);
  shadow(g,0,0,length*1.5,1.45);
  box(g,0,height/2,0,length,height,.66,0x906c4f);
  box(g,0,height,0,length+.04,.064,.71,birch);
  const count = Math.ceil(length/.6);
  for (let i=0; i<count; i++) {
    const offset = (i+.5)*length/count-length/2;
    for (const side of [-1,1]) box(g,offset,height/2,side*.334,length/count-.012,height-.06,.03,oak);
  }
  return g;
}

function lounge(parent,x,z,fabric) {
  const g = group(parent,x,z);
  box(g,0,.023,0,2.76,.031,4.45,0xded2bf);
  for (const side of [-1,1]) {
    const sofa = group(g,0,side*1.38,side>0 ? halfTurn : 0);
    shadow(sofa,0,0,3.25,1.88,.044);
    if (models.has("sofa")) {
      placeModel(sofa,"sofa","x",2.24).position.y = .04;
      continue;
    }
    box(sofa,0,.244,0,2.24,.31,.88,fabric);
    box(sofa,0,.59,-.395,2.24,.61,.175,fabric);
    for (const i of [-1,1]) {
      box(sofa,i*.504,.418,0,.985,.16,.706,fabric);
      box(sofa,i*.506,.68,-.298,.982,.486,.164,fabric).rotation.x = -.14;
      box(sofa,i*1.07,.48,0,.15,.48,.9,fabric);
      box(sofa,i*.88,.638,-.08,.208,.34,.376,side>0 ? oak : 0x827a69).rotation.z = i*.24;
    }
  }
  shadow(g,0,0,2.12,1.68,.045);
  cylinder(g,0,.43,0,.625,.084,birch);
  cylinder(g,0,.22,0,.16,.43,iron);
  plant(g,.25,0,.225,.477);
  box(g,-.21,.49,.07,.24,.038,.29,white).rotation.y = -.31;
  return g;
}

function amenities(g) {
  const kitchen = cabinet(g,-9.5,-8.07,quarter,5.15,.93);
  box(kitchen,0,.97,0,5.22,.084,.74,white);
  for (let i=-3; i<=3; i++) box(kitchen,i*.73,2.33,-.115,.718,.98,.44,birch);
  box(kitchen,.53,1.012,0,.83,.02,.47,iron);
  cylinder(kitchen,.78,1.163,-.21,.024,.31,iron);
  box(kitchen,.78,1.31,-.12,.05,.05,.23,iron);
  box(kitchen,1.89,1.32,0,.61,.61,.48,ink);
  box(kitchen,1.89,1.29,.235,.4,.39,.06,iron);
  cabinet(g,-6.05,-10.32,0,3.8);
  for (let i=0; i<3; i++) {
    cylinder(g,-7.25+i*1.18,.38,-9.6,.043,.76,ink);
    cylinder(g,-7.25+i*1.18,.79,-9.6,.27,.105,oak);
  }
  box(g,-7.24,.018,-7.14,3.32,.024,2.64,0xaaa57d);
  for (const [x,z,color] of [[-8,-6.45,0x7596aa],[-8,-7.68,0x567689],[-6.4,-7.67,0x849747]]) {
    mesh(g,ball,color,x,.38,z,.646,.44,.617);
    mesh(g,ball,color,x-.25,.605,z,.4,.48,.552);
  }
  cylinder(g,-6.79,.29,-6.55,.39,.58,oak);
  const coffee = cabinet(g,-3.15,-2.2,quarter,3.8);
  box(coffee,0,1.09,0,3.93,.065,.75,white);
  box(coffee,-1.28,1.44,0,.69,.67,.56,iron);
  box(coffee,-1.28,1.41,.286,.45,.362,.04,ink);
  for (let i=0; i<4; i++) cylinder(coffee,-.56+i*.25,1.22,.094,.079,.19,white);
  plant(coffee,1.25,0,.48,1.14);
  box(g,-3.15,.891,.225,.81,1.78,.93,iron);
  for (let i=0; i<4; i++) box(g,-2.74,.33+.371*i,.225,.016,.266,.776,0x95a7aa);
  for (const x of [-.85,3.94]) {
    const credenza = cabinet(g,x,-4.14,0,2.52);
    for (let i=0; i<6; i++) {
      box(credenza,-.97+i*.104,1.272,0,.095,.382,.31,[iron,white,oak][i%3]);
    }
    plant(credenza,.75,0,.33,1.1);
  }
  cabinet(g,9.46,7.68,quarter,4.32);
  plant(g,9.46,6,.42,1.1);
  box(g,9.46,1.13,8.9,.31,.08,.43,iron).rotation.y = -.15;
  box(g,9.46,1.195,8.9,.29,.05,.39,white).rotation.y = -.18;
  plant(g,9.46,7.44,.26,1.1);
  const desk = cabinet(g,8.16,-8.07,0,3.43,1.11);
  const logo = new T.MeshBasicMaterial({map:texture(c => {
    c.fillStyle = "#f8f6f1";
    c.fillRect(0,0,512,256);
    c.fillStyle = "#303132";
    c.font = "bold 78px sans-serif";
    c.fillText("AGENT OS",40,155);
  })});
  box(desk,0,.71,.39,2.11,.8,.06,logo);
  box(desk,-.12,1.265,-.2,.71,.42,.05,iron);
  plant(desk,1.22,.014,.365,1.16);
  box(g,6.24,1.33,-9.12,.097,2.66,3.36,oak);
  const elevator = group(g,8.76,-1.77,quarter);
  box(elevator,0,1.57,0,3.82,3.14,1.74,0xa29f9d);
  box(elevator,0,3.14,0,3.94,.11,1.84,ink);
  for (const side of [-1,1]) {
    box(elevator,0,1.26,side*.88,2.38,2.52,.07,iron);
    for (const dx of [-.54,.54]) box(elevator,dx,1.18,side*.93,1.052,2.36,.04,0xabaeb1);
    box(elevator,0,2.7,side*.89,.58,.17,.06,ink);
  }
  glazing(g,9.88,1.91,quarter,3.72,3);
  for (const [x,z] of [[-9.36,10.1],[-3.76,9.99],[-3.21,1.39],[-3.36,-4.58],
    [-3.74,-10],[9.27,-10.05],[9.32,10.21],[8.5,10.21],[6.91,-3.82]]) plant(g,x,z,1.16);
}

// Static instances share geometry and materials. Role meshes stay individually pickable.
function batch(scene, root) {
  root.updateMatrixWorld(true);
  const batches = new Map();
  root.traverse(item => {
    if (!item.isMesh || !item.visible) return;
    const shape = item.geometry, mat = item.material;
    const key = shape.type === "BufferGeometry" ? shape.uuid + mat.uuid :
      JSON.stringify([shape.type,shape.parameters,mat.type,mat.map?.uuid,mat.transparent,mat.opacity]);
    if (!batches.has(key)) batches.set(key,[]);
    batches.get(key).push(item);
  });
  for (const items of batches.values()) {
    const first = items[0], mat = first.material.clone();
    mat.color.set(0xffffff);
    const instances = new T.InstancedMesh(first.geometry,mat,items.length);
    instances.castShadow = instances.receiveShadow = first.castShadow;
    items.forEach((item,i) => {
      instances.setMatrixAt(i,item.matrixWorld);
      instances.setColorAt(i,item.material.color);
    });
    scene.add(instances);
  }
}

export function buildInterior(scene) {
  const root = new T.Group(), places = [];
  shell(root);
  const seats = meeting(root,8,5.6,true);
  meeting(root,2.61,5.18,false);
  const rear = meeting(root,-2.6,5.24,false);
  amenities(root);
  island(root,-1.25,6.18,4,quarter,places);
  island(root,4.62,6.18,4,quarter,places);
  island(root,-.88,-7.59,2,quarter,places);
  island(root,3.82,-7.59,2,quarter,places);
  const sofas = lounge(root,-.24,-1.22,0xbfbab1);
  const leather = lounge(root,3.08,-1.22,0xad6846);
  const reception = chair(root,8.28,-9.17,0);
  // The standing SYSTEM actor needs the aisle in front of the reception partition.
  const [systemSeat, extraSeat] = models.has("system") ? [places[21],places[23]] : [places[23],places[21]];
  const guests = [seats[4],rear[3],reception,places[0],places[5],places[7],places[9],
    places[13],places[16],places[19],extraSeat,places[22],
    group(sofas,.47,-1.26),group(sofas,-.47,-1.26),group(sofas,0,1.26,halfTurn),
    group(leather,.31,-1.26),group(root,-4.31,2.46),group(root,6.48,.65,halfTurn),
    group(root,.97,-4.82,.42)];
  if (models.has("guest")) {
    const visitor = group(root,8.3,-5.35,halfTurn*.30);
    placeModel(visitor,"guest","y",1.76);
  } else {
    guests.push(group(root,7.3,4.25,-quarter));
  }
  guests.forEach((seat,i) => {
    const rig = person(seat,"", [0x576675,0x825c52,0x5e867c,0xc3aa8a,0x56505c][i%5],i);
    applyPose(rig,makeMover({x:0,z:0,face:0,pose:i<16 ? "sit":"stand"}),"",0,i);
  });
  batch(scene,root);
  return [places[2],places[10],places[15],places[17],systemSeat];
}

export function person(parent, role, color, i) {
  const rig = makeCharacter(parent,role,color);
  const skin = [0xc48968,0xe0ad87,0xa56b4f,0xe6b799][i%4];
  rig.head.material.color.set(skin);
  rig.head.scale.setScalar(1.13);
  mesh(rig.torso,ball,i%3===0 ? 0x73442d : 0x352a26,0,.813,-.021,.181,.129,.181);
  if (i%3===0) mesh(rig.torso,ball,0x73442d,0,.666,-.136,.155,.212,.091);
  for (const side of [-1,1]) {
    cylinder(rig.torso,side*.219,.376,.025,.073,.35,color).rotation.x = -.18;
    cylinder(rig.torso,side*.245,.241,.203,.054,.31,skin).rotation.x = quarter;
    box(rig.torso,side*.06,.753,.153,.027,.029,.023,ink);
  }
  return rig;
}
