"""
Корпус для плати E77R (25 x 100 мм) + 18650. Параметрична модель CadQuery.
Система координат = система координат STEP-моделі:
  X 0..25, Y 0..100 (плата), Z=0 – верхня поверхня плати, плата вниз до -1.6.
Деталі: LID (верхня частина) і TRAY (нижня частина з відсіком акумулятора).
Скріплення: 4 саморізи Ø2.5 x 12 мм через отвори плати (знизу вгору).
"""
import cadquery as cq

# ---------------- параметри ----------------
T        = 1.6      # товщина стінок
GAP      = 0.5      # зазор між платою і стінкою
PCB_W, PCB_L, PCB_T = 25.0, 100.0, 1.6
Z_CEIL   = 4.8      # внутрішня стеля над платою (над SMD та USB-C)
Z_FLOOR  = -23.3    # внутрішнє дно (акумулятор + 0.7 мм)
ZP       = -2.0     # площина рознімання
HOLES    = [(2.5, 2.5), (22.5, 2.5), (2.5, 97.5), (22.5, 97.5)]
R_LIDPOST, PILOT_D = 3.2, 2.2     # стійка у кришці + отвір під саморіз Ø2.5
R_TUBE, BORE_D, LEDGE_Z, SCREW_CLR = 3.8, 5.6, -8.0, 2.8
USB_Y, USB_Z, USB_W, USB_H = 12.0, 1.45, 12.4, 5.9
DC_Y, DC_Z, DC_D = 11.25, -7.76, 11.0
SMA_X, SMA_Z, SMA_D = 12.5, 0.45, 7.4
LED_X0, LED_X1, LED_Y, LED_W = 3.5, 21.5, 50.0, 2.0

ix0, ix1 = -GAP, PCB_W + GAP
iy0, iy1 = -GAP, PCB_L + GAP
ox0, ox1, oy0, oy1 = ix0 - T, ix1 + T, iy0 - T, iy1 + T
zb, zt = Z_FLOOR - T, Z_CEIL + T

def box(x0, x1, y0, y1, z0, z1, r=0.0):
    b = cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
    return b.edges("|Z").fillet(r) if r > 0 else b

def cyl(cx, cy, r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(cx, cy).circle(r).extrude(z1 - z0)

# ---------------- оболонка ----------------
shell = box(ox0, ox1, oy0, oy1, zb, zt, T).cut(box(ix0, ix1, iy0, iy1, Z_FLOOR, Z_CEIL))
lid  = shell.intersect(box(ox0-1, ox1+1, oy0-1, oy1+1, ZP, zt+1))
tray = shell.intersect(box(ox0-1, ox1+1, oy0-1, oy1+1, zb-1, ZP))

# шпунт: язичок на піддоні, паз у кришці
A = box(ix0, ix1, iy0, iy1, ZP-1, 0)
def ring(off, z0, z1):
    return box(ix0-off, ix1+off, iy0-off, iy1+off, z0, z1, off).cut(A)
tray = tray.union(ring(0.70, ZP, -0.5))
lid  = lid.cut(ring(0.85, ZP-0.1, -0.3))

# ---------------- кришка: стійки під саморізи + вікно під LED ----------------
for (x, y) in HOLES:
    lid = lid.union(cyl(x, y, R_LIDPOST, 0.0, Z_CEIL + 0.3))
    lid = lid.cut(cyl(x, y, PILOT_D/2, 0.0, 5.8))
slot = (cq.Workplane("XY").workplane(offset=Z_CEIL-0.2)
        .center((LED_X0+LED_X1)/2, LED_Y).slot2D(LED_X1-LED_X0, LED_W).extrude(T+0.5))
lid = lid.cut(slot)

# ---------------- піддон: труби під гвинти з упором головки ----------------
for (x, y) in HOLES:
    tube = cyl(x, y, R_TUBE, Z_FLOOR-0.2, -PCB_T)
    tray = tray.union(tube)
    tray = tray.cut(cyl(x, y, BORE_D/2, zb-0.5, LEDGE_Z-1.6))
    tray = tray.cut(cyl(x, y, SCREW_CLR/2, LEDGE_Z-1.7, -PCB_T+0.5))

# ---------------- вирізи під роз'єми (в обох частинах) ----------------
usb = (cq.Workplane("XY").box(3.0, USB_W, USB_H, centered=(False, True, True))
       .edges("|X").fillet(1.5).translate((ox0-1.0, USB_Y, USB_Z)))
dc  = cq.Workplane("YZ").workplane(offset=ix1-0.1).center(DC_Y, DC_Z).circle(DC_D/2).extrude(T+1.5)
sma = cq.Workplane("XZ").workplane(offset=-(iy1-0.1)).center(SMA_X, SMA_Z).circle(SMA_D/2).extrude(-(T+1.5))
sma_pocket = cq.Workplane("XY").box(7.1, 1.1, 7.1, centered=(True, False, True)).translate((SMA_X, iy1-0.1, SMA_Z))
for cut in (usb, dc, sma, sma_pocket):
    lid, tray = lid.cut(cut), tray.cut(cut)

if __name__ == "__main__":
    for n, p in (("lid", lid), ("tray", tray)):
        s = p.val(); bb = s.BoundingBox()
        print(n, "valid", s.isValid(), "solids", len(p.solids().vals()), "vol cm3", round(s.Volume()/1000,2),
              "bbox", [round(v,1) for v in (bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)])
