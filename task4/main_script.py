import numpy as np
import sys

def draw_matplotlib(filename: str):
    import matplotlib.pyplot as plt
    from matplotlib.colors import Normalize
    from matplotlib import cm

    figure = plt.figure(figsize=(5, 4))
    axis = figure.add_subplot(111, projection='3d')
    x, y, val = [], [], []
    with open(filename, "r") as fd:
        for line in fd:
            ss = line.split()
            if len(ss) == 3:
                x.append(float(ss[0]))
                y.append(float(ss[1]))
                val.append(float(ss[2]))
            else:
                Kx, x0, y0, x1, y1, iter_nums_count, dx, dy, counter, num_cells, scc_comps_count, sec, ln_lambda, metrich_entropy_of_potok = map(
                    float, line.split())
                Kx, iter_nums_count, counter, num_cells, scc_comps_count = int(Kx), int(iter_nums_count), int(
                    counter), int(num_cells), int(scc_comps_count)


    cmap = cm.get_cmap('jet')
    norm = Normalize(vmin=min(val), vmax=max(val))
    colors = cmap(norm(val))
    axis.bar3d(x, y, np.zeros_like(x), dx, dy, val, shade=True, color=colors)
    plt.xlim(x0,y0)
    plt.xlim(y1,y0)
    plt.savefig(f"res{iter_nums_count}.png")
    plt.show()


draw_matplotlib(sys.argv[1])