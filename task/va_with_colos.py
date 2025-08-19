from matplotlib import pyplot as plt
import numpy as np
import sys

func_osn = sys.argv[1]

with open('output.txt', 'r') as file:
    lines = file.readlines()

lines = [line.strip() for line in lines]
Sx, Sy, K, Fx, Fy, x0, x1, y0, y1, time = lines
Sx, Sy, K, Fx, Fy, x0, x1, y0, y1, time = float(Sx), float(Sy), int(K), Fx, Fy, float(x0), float(x1), float(y0), float(
    y1), float(time)

# cmap = plt.cm.Paired
cmap = plt.cm.Pastel2

num_colors = cmap.N

colors = []


for i in range(num_colors):
    # rgb (float (0,1))
    color = cmap(i)[:3]
    # to [0,255]
    color_255 = tuple(int(c * 255) for c in color)
    colors.append(color_255)

print(colors)

nodes = []
lengths = []
with open("scc_output.txt") as file:
    for line in file:
        # _m = list(map(int, line.split()))
        _m = np.asarray(list(map(int, line.split())), int)
        # nodes.extend(_m)
        nodes.append(_m)
        lengths.append(len(_m))
# nodes = np.asarray(nodes, int)
lengths.sort(reverse=True)
nodes2 = []
with open("max_circuits.txt") as file:
    for line in file:
        nodes2.append(np.asarray(list(map(int, line.split())), int))

nodes3 = []
with open("min_circuits.txt") as file:
    for line in file:
        nodes3.append(np.asarray(list(map(int, line.split())), int))

if len(nodes2) > len(colors):
    sys.stderr.write("num of sccs previshaet dopystimiy nabor colors")


def get_shape(elems):
    s = 0
    for elem in elems:
        s += len(elem)
    return s


print('max/min_cycle_count_vertexes (..., ...), num_vertexes in scc (...)', get_shape(nodes2), get_shape(nodes3),
      get_shape(nodes), sep=' , ')
print('K', K)
print('Sx', Sx)
print('Sy', Sy)

img = np.full(K * K, 255, dtype=np.uint8)
# img[nodes-1] = 200
img = np.resize(img, (K, K))
img_3d = np.repeat(img[:, :, np.newaxis], 3, axis=2)

for ii, m in enumerate(nodes):
    j = (m - 1) // K
    i = (m - 1) % K
    img_3d[j, i, :] = colors[ii]

for m, M, c in zip(nodes2, nodes3, colors):
    j = (m - 1) // K
    i = (m - 1) % K
    # img_3d[j, i, :] = c
    img_3d[j, i, :] = (255, 0, 0)

    j = (M - 1) // K
    i = (M - 1) % K
    img_3d[j, i, :] = (0, 0, 255)

# plt.imshow(img_3d, extent=[x0,x1,y0,y1])
# plt.savefig(f'va_ploting3.png', dpi=2000, bbox_inches='tight', pad_inches=0)
# plt.show()

fig, ax = plt.subplots(figsize=(8, 8))

ax.imshow(img_3d, extent=[x0, x1, y0, y1])
ax.set_title(
    f"scc len is {lengths}\ncells = {K}^2, diam = ({Sx:.6f}, {Sy:.6f})\nfunc_osn = {func_osn}\nВремя выполнения: {time} (секунд)")


plt.subplots_adjust(hspace=0.2)
# cbar_ax = fig.add_axes([0.1, 0.02, 0.8, 0.03])
cbar_ax = fig.add_axes([0.3, 0.02, 0.4, 0.03])

colors_array = np.asarray(colors[:len(nodes2)], np.uint8)
cbar_img = np.tile(colors_array[np.newaxis, ...], (len(colors_array), 1, 1))  # Массив для полосы


cbar_ax.imshow(cbar_img, aspect='auto')

cbar_ax.set_xticks([])
cbar_ax.set_yticks([])
# cbar_ax.set_xticks(np.linspace(0, 1, num_colors))
# cbar_ax.set_xticklabels([f'Color {i+1}' for i in range(num_colors)], rotation=45)

plt.savefig(f'va_ploting3.png', dpi=2000, bbox_inches='tight', pad_inches=0)
plt.show()
