import csv
import pickle
import os
import codecs

import numpy as np
import random
from urllib.request import urlopen

import matplotlib.pyplot as plt
import pandas as pd
import math


def haversine(p1, p2):
    lat1, lon1 = p1
    lat2, lon2 = p2
    # Радиус Земли в километрах
    R = 6371.0

    # Преобразование градусов в радианы
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    # Разности координат
    delta_lat = lat2_rad - lat1_rad
    delta_lon = lon2_rad - lon1_rad

    # Формула Хаверсина
    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) *
         math.sin(delta_lon / 2) ** 2)

    c = 2 * math.asin(math.sqrt(a))

    # Расстояние
    distance = R * c
    return distance



class TravelingSalesmanProblem:
    """This class encapsulates the Traveling Salesman Problem.
    City coordinates are read from an online file and distance matrix is calculated.
    The data is serialized to disk.
    The total distance can be calculated for a path represented by a list of city indices.
    A plot can be created for a path represented by a list of city indices.

    :param name: The name of the corresponding TSPLIB problem, e.g. 'burma14' or 'bayg29'.
    """

    def __init__(self, name, use_csv=True, standart_used=False):
        """
        Creates an instance of a TSP

        :param name: name of the TSP problem
        """

        # initialize instance variables:
        self.name = name
        self.locations = []
        self.distances = []
        self.citiesNames = []
        self.populations = []
        self.use_csv = use_csv
        self.standart_used = standart_used
        self.tspSize = 0


        # initialize the data:
        self.__initData()

    def __len__(self):
        """
        returns the length of the underlying TSP
        :return: the length of the underlying TSP (number of cities)
        """
        return self.tspSize

    def __initData(self):
        """Reads the serialized data, and if not available - calls __create_data() to prepare it
        """

        # # attempt to read serialized data:
        # try:
        #     self.locations = pickle.load(open(os.path.join("tsp-data", self.name + "-loc.pickle"), "rb"))
        #     self.distances = pickle.load(open(os.path.join("tsp-data", self.name + "-dist.pickle"), "rb"))
        #     self.citiesNames = pickle.load(open(os.path.join("tsp-data", self.name + "-names.pickle"), "rb"))
        #     self.populations = pickle.load(open(os.path.join("tsp-data", self.name + "-populations.pickle"), "rb"))
        # except (OSError, IOError):
        #     pass
        #
        # # serailized data not found - create the data from scratch:
        # if not self.locations or not self.distances or not self.citiesNames or not self.populations:
        #     self.__createData()

        self.__createData()
        # set the problem 'size':
        self.tspSize = len(self.locations)

    def __createData(self):
        """Reads the desired TSP file from the Internet, extracts the city coordinates, calculates the distances
        between every two cities and uses them to populate a distance matrix (two-dimensional array).
        It then serializes the city locations and the calculated distances to disk using the pickle utility.
        """
        # self.locations = []

        if self.use_csv and not self.standart_used:
            df = pd.read_csv(self.name + '.csv')
            df.reset_index(inplace=True)
            self.df = df
            if 'address' not in df:
                df['address'] = 'Empty'
            if 'population' not in df:
                df['population'] = 0.0
            for i, row in df.iterrows():
                row = row.tolist()
                i, geo_lat, geo_lon, population, address = row
                self.locations.append(np.array([geo_lat, geo_lon], dtype=np.float32))
                self.citiesNames.append(address)
                self.populations.append(population)
        elif self.use_csv and self.standart_used:
            df = pd.read_csv(self.name + '.csv')
            df.reset_index(inplace=True)
            self.df = df
            if df.shape[1] != 4:
                raise Exception('df.shape[1] < 4. not allowed standard')
            for i, row in df.iterrows():
                row = row.tolist()
                geo_lat, geo_lon, population, address = row
                self.locations.append(np.array([geo_lat, geo_lon], dtype=np.float32))
                self.citiesNames.append(address)
                self.populations.append(population)

        else:

            # open whitespace-delimited file from url and read lines from it:
            with open(self.name + ".tsp", 'rb') as f:
                reader = csv.reader(codecs.iterdecode(f, 'utf-8'), delimiter=" ", skipinitialspace=True)

                # skip lines until one of these lines is found:
                for row in reader:
                    if row[0] in ('DISPLAY_DATA_SECTION', 'NODE_COORD_SECTION'):
                        break

                # read data lines until 'EOF' found:
                for row in reader:
                    if row[0] != 'EOF':
                        # remove index at beginning of line:
                        name = 'not specified'
                        population = 0
                        # convert x,y coordinates to ndarray:
                        row = row[1:]
                        self.locations.append(np.asarray(row, dtype=np.float32))
                        self.citiesNames.append(name)
                        self.populations.append(population)
                    else:
                        break

        # set the problem 'size':
        self.tspSize = len(self.locations)

        # print data:
        print("length = {}, locations = {}".format(self.tspSize, self.locations))

        # initialize distance matrix by filling it with 0's:
        self.distances = [[0] * self.tspSize for _ in range(self.tspSize)]

        # populate the distance matrix with calculated distances:
        for i in range(self.tspSize):
            for j in range(i + 1, self.tspSize):
                # calculate euclidean distance between two ndarrays:
                # distance = np.linalg.norm(self.locations[j] - self.locations[i])
                distance = haversine(self.locations[j], self.locations[i])
                self.distances[i][j] = distance
                self.distances[j][i] = distance
                # print("{}, {}: location1 = {}, location2 = {} => distance = {}".format(i, j, self.locations[i], self.locations[j], distance))
                print("{}, {}: location1 = {}, location2 = {} => distance = {}".format(i, j, self.citiesNames[i], self.citiesNames[j], distance))

        # serialize locations and distances:
        if not os.path.exists("tsp-data"):
            os.makedirs("tsp-data")
        pickle.dump(self.locations, open(os.path.join("tsp-data", self.name + "-loc.pickle"), "wb"))
        pickle.dump(self.distances, open(os.path.join("tsp-data", self.name + "-dist.pickle"), "wb"))
        pickle.dump(self.citiesNames, open(os.path.join("tsp-data", self.name + "-names.pickle"), "wb"))
        pickle.dump(self.populations, open(os.path.join("tsp-data", self.name + "-populations.pickle"), "wb"))

    def getTotalDistance(self, indices):
        """Calculates the total distance of the path described by the given indices of the cities

        :param indices: A list of ordered city indices describing the given path.
        :return: total distance of the path described by the given indices
        """
        # distance between th elast and first city:
        distance = self.distances[indices[-1]][indices[0]]

        # add the distance between each pair of consequtive cities:
        for i in range(len(indices) - 1):
            distance += self.distances[indices[i]][indices[i + 1]]

        return distance

    def plotData(self, indices):
        """plots the path described by the given indices of the cities

        :param indices: A list of ordered city indices describing the given path.
        :return: the resulting plot
        """

        # plot the dots representing the cities:
        plt.scatter(*zip(*self.locations), marker='.', color='red')

        # create a list of the corresponding city locations:
        locs = [self.locations[i] for i in indices]
        locs.append(locs[0])

        # plot a line between each pair of consequtive cities:
        plt.plot(*zip(*locs), linestyle='-', color='blue')

        return plt

    # def customPlot(self, indices):
    #     import plotly.express as px
    #     import geopandas as gpd
    #     from shapely.geometry import Point, LineString
    #     import matplotlib.pyplot as plt
    #
    #     # Задаем координаты двух городов в Крыму (например, Симферополь и Ялта)
    #     cities = gpd.GeoDataFrame({
    #         "city": ["Симферополь", "Ялта"],
    #         "geometry": [Point(34.1108, 44.9482), Point(34.1615, 44.4958)]  # Долгота, широта
    #     }, crs="EPSG:4326")
    #
    #     # Создаем линию между городами
    #     line = LineString([cities.geometry[0], cities.geometry[1]])
    #     line_gdf = gpd.GeoDataFrame(geometry=[line], crs="EPSG:4326")
    #
    #     # Переводим в проекцию Mercator для корректного отображения
    #     cities = cities.to_crs("EPSG:3857")
    #     line_gdf = line_gdf.to_crs("EPSG:3857")
    #
    #     # Отображение карты с точками и линией
    #     fig, ax = plt.subplots(figsize=(10, 6))
    #     cities.plot(ax=ax, color="red", markersize=100, label="Города")
    #     line_gdf.plot(ax=ax, color="blue", linewidth=2, label="Линия между городами")
    #
    #     # Настройка отображения и легенды
    #     ax.set_title("Прямая линия между городами Крыма")
    #     ax.legend()
    #     plt.show()
    #
    #
    #     fig = px.scatter_geo(self.df, lat='geo_lat', lon='geo_lon', color='population',
    #                          hover_name='address',
    #                          title='Earthquakes Around the World', scope='europe',
    #                          # projection='winkel tripel',
    #                          )
    #     fig.update_geos(projection_type = "natural earth", center = {'lat': np.mean(self.df.geo_lat), 'lon': np.mean(self.df.geo_lon)},
    #                          lataxis_range=[44, 46],  # Установить диапазон широты
    #                          lonaxis_range=[32, 38])  # Установить диапазон долготы)
    #     fig.show()

    def crimeaPloting(self, indixes):
        import pandas as pd
        import plotly.graph_objects as go
        import re
        # Загрузка данных
        df = self.df
        df['address_short'] = df['address'].apply(lambda city: re.search(r'г .*', city).group(0) if pd.notnull(city) else city)

        # Создание базовой карты с точками для каждого города
        fig = go.Figure()

        # Добавляем точки на карту
        fig.add_trace(go.Scattergeo(
            lon=df['geo_lon'],
            lat=df['geo_lat'],
            text=df['address_short'],
            # hoverinfo=df['address'] + ", population is " + df['population'].astype(str),
            hoverinfo='text', # ['lon', 'lat', 'location', 'text', 'name'] joined with '+' characters
            mode='markers+text',
            showlegend=False,
            marker=dict(size=6, color='red'),
            textposition="top center",

        ))

        # Добавляем линии между городами
        for i_ in range(len(indixes)-1):
            i = indixes[i_]
            i_next = indixes[i_+1]
            fig.add_trace(go.Scattergeo(
                lon=[df['geo_lon'].iloc[i], df['geo_lon'].iloc[i_next]],
                lat=[df['geo_lat'].iloc[i], df['geo_lat'].iloc[i_next]],
                mode='lines',
                showlegend=False,
                line=dict(width=1, color='blue')
            ))
        # for i in range(len(df) - 1):
        #     fig.add_trace(go.Scattergeo(
        #         lon=[df['geo_lon'].iloc[i], df['geo_lon'].iloc[i + 1]],
        #         lat=[df['geo_lat'].iloc[i], df['geo_lat'].iloc[i + 1]],
        #         mode='lines',
        #         line=dict(width=2, color='blue')
        #     ))

        # Настройка карты
        fig.update_geos(
            projection_type="winkel tripel",
            center=dict(lat=44.95, lon=34.1),  # Центр Крыма
            lataxis_range=[44, 47],  # Установить диапазон широты
            lonaxis_range=[32, 37]  # Установить диапазон долготы
        )

        fig.update_layout(
            title="Карта Крыма с городами и линиями",
            geo=dict(
                scope='europe',
                landcolor="lightgreen",
                coastlinecolor="blue",
                lakecolor='cyan',
                oceancolor='cyan',
                rivercolor='cyan',
                showcoastlines=True,
                showcountries=True,
                showframe=True,
                showlakes=True,
                showland=True,
                showocean=True,
                showrivers=True,
            )
        )

        fig.show()

# testing the class:
def main():
    # # create a problem instance:
    # tsp = TravelingSalesmanProblem("bayg29")
    #
    # # generate a random solution and evaluate it:
    # #randomSolution = random.sample(range(len(tsp)), len(tsp))
    #
    # # see http://elib.zib.de/pub/mp-testdata/tsp/tsplib/tsp/bayg29.opt.tour
    # optimalSolution = [0, 27, 5, 11, 8, 25, 2, 28, 4, 20, 1, 19, 9, 3, 14, 17, 13, 16, 21, 10, 18, 24, 6, 22, 7, 26, 15, 12, 23]
    #
    # print("Problem name: " + tsp.name)
    # print("Optimal solution = ", optimalSolution)
    # print("Optimal distance = ", tsp.getTotalDistance(optimalSolution))
    #
    # # plot the solution:
    # plot = tsp.plotData(optimalSolution)
    # plot.show()

    # create a problem instance:
    tsp = TravelingSalesmanProblem("crimea_cities")

    # generate a random solution and evaluate it:
    randomSolution = random.sample(range(len(tsp)), len(tsp))

    print("Problem name: " + tsp.name)
    print("random Solution = ", randomSolution)
    print("random solution distance = ", tsp.getTotalDistance(randomSolution))

    # plot the solution:
    # plot = tsp.plotData(randomSolution)
    tsp.crimeaPloting(randomSolution)
    # plot.show()


if __name__ == "__main__":
    main()

