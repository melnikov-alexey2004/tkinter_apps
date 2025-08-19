import random
import typing
import numpy as np
import matplotlib.pyplot as plt
import tsp
import shapely.ops
import shapely


class VehicleRoutingProblem:

    def __init__(self, tspName, numOfVehicles, depotIndex):
        """
        Creates an instance of a VRP
        :param tspName: name of the underlying TSP
        :param numOfVehicles: number of vehicles used
        :param depotIndex: the index of the TSP city that will be used as the depot location
        """
        self.tsp = tsp.TravelingSalesmanProblem(tspName)
        self.numOfVehicles = numOfVehicles
        self.depotIndex = depotIndex

    def __len__(self):
        """
        returns the number of indices used to internally represent the VRP
        :return: the number of indices used to internally represent the VRP
        """
        return len(self.tsp) + self.numOfVehicles - 1

    def getRoutes(self, indices):
        """
        breaks the list of given indices into separate routes,
        by detecting the 'separator' indices
        :param indices: list of indices, including 'separator' indices
        :return: a list of routes, each route being a list of location indices from the tsp problem
        """

        # initialize lists:
        routes = []
        route = []

        # loop over all indices in the list:
        for i in indices:

            # skip depot index:
            if i == self.depotIndex:
                continue

            # index is part of the current route:
            if not self.isSeparatorIndex(i):
                route.append(i)

            # separator index - route is complete:
            else:
                routes.append(route)
                route = []  # reset route

        # append the last route:
        if route or self.isSeparatorIndex(i):
            routes.append(route)

        return routes

    def isSeparatorIndex(self, index):
        """
        Finds if curent index is a separator index
        :param index: denotes the index of the location
        :return: True if the given index is a separator
        """
        # check if the index is larger than the number of the participating locations:
        return index >= len(self) - (self.numOfVehicles - 1)

    def getRouteDistance(self, indices):
        """Calculates total the distance of the path that starts at the depo location and goes through
        the cities described by the given indices

        :param indices: a list of ordered city indices describing the given path.
        :return: total distance of the path described by the given indices
        """
        if not indices:
            return 0

        # find the distance between the depo location and the city:
        distance = self.tsp.distances[self.depotIndex][indices[0]]

        # add the distance between the last city and the depot location:
        distance += self.tsp.distances[indices[-1]][self.depotIndex]

        # add the distances between the cities along the route:
        for i in range(len(indices) - 1):
            distance += self.tsp.distances[indices[i]][indices[i + 1]]
        return distance

    def getTotalDistance(self, indices):
        """Calculates the combined distance of the various paths described by the given indices

        :param indices: a list of ordered city indices and separator indices describing one or more paths.
        :return: combined distance of the various paths described by the given indices
        """
        totalDistance = 0
        for route in self.getRoutes(indices):
            routeDistance = self.getRouteDistance(route)
            #print("- route distance = ", routeDistance)
            totalDistance += routeDistance
        return totalDistance

    def getMaxDistance(self, indices):
        """Calculates the max distance among the distances of the various paths described by the given indices

        :param indices: a list of ordered city indices and separator indices describing one or more paths.
        :return: max distance among the distances of the various paths described by the given indices
        """
        maxDistance = 0
        for route in self.getRoutes(indices):
            routeDistance = self.getRouteDistance(route)
            #print("- route distance = ", routeDistance)
            maxDistance = max(routeDistance, maxDistance)
        return maxDistance

    def getAllDistance(self, indices):
        distances = []
        for route in self.getRoutes(indices):
            routeDistance = self.getRouteDistance(route)
            # print("- route distance = ", routeDistance)
            distances.append(routeDistance)
        return distances

    def getAvgDistance(self, indices):
        """Calculates the average distance among the distances of the various paths described by the given indices
        Does not consider empty paths

        :param indices: a list of ordered city indices and separator indices describing one or more paths.
        :return: max distance among the distances of the various paths described by the given indices
        """

        routes = self.getRoutes(indices)
        totalDistance = 0
        counter = 0
        for route in routes:
            if route:  # consider only routes that are not empty
                routeDistance = self.getRouteDistance(route)
                # print("- route distance = ", routeDistance)
                totalDistance += routeDistance
                counter += 1
        return totalDistance/counter

    def getCurve(self, indices) ->  typing.Union[shapely.geometry.LineString, shapely.geometry.Point]:
        """Calculates total the distance of the path that starts at the depo location and goes through
        the cities described by the given indices

        :param indices: a list of ordered city indices describing the given path.
        :return: total distance of the path described by the given indices
        """
        if not indices:
            return shapely.Point(self.tsp.locations[self.depotIndex])

        points = [self.tsp.locations[self.depotIndex]]
        for i in range(len(indices)):
            points.append(self.tsp.locations[i])
        points += [self.tsp.locations[self.depotIndex]]

        return shapely.LineString(points)

    def findIntersections(self, indices):
        """Calculates the combined distance of the various paths described by the given indices

        :param indices: a list of ordered city indices and separator indices describing one or more paths.
        :return: combined distance of the various paths described by the given indices
        """
        total = 0
        intersections = 0
        self_intersections = 0
        curves = []
        totalDistance = 0.
        for route in self.getRoutes(indices):
            if not route: continue
            curve = self.getCurve(route)
            curves.append(curve)
            totalDistance += curve.length
            #  'geom_type',
            #  'geometryType',
            if isinstance(
                curve, shapely.LineString
            ):

                polygons = list(shapely.ops.polygonize(shapely.ops.unary_union(curve)))
                self_intersections += len(polygons)

        for i in range(len(curves)-1):
            for j in range(i+1, len(curves)):
                ret = curves[i].intersection(curves[j])

                if bool(ret): # empty
                    pass
                elif isinstance(ret, shapely.MultiPoint):
                    ret = list(ret.geoms)
                    intersections += len(ret)
                elif isinstance(ret, shapely.Point):
                    intersections += 1
                elif isinstance(ret, shapely.LineString):
                    ret = list(ret.coords)
                    intersections += len(ret)

        total = intersections + self_intersections
        return totalDistance/len(curves), intersections, self_intersections

    def fastFindIntersections(self, indices):
        """Calculates the combined distance of the various paths described by the given indices

        :param indices: a list of ordered city indices and separator indices describing one or more paths.
        :return: combined distance of the various paths described by the given indices
        """
        total = 0
        intersections = 0
        self_intersections = 0
        curves = []
        totalDistance = 0.
        totalDistances = []
        lenOfCurves = 0
        continueCount = 0
        for route in self.getRoutes(indices):
            points = []
            for i in range(len(route)):
                points.append(self.tsp.locations[i])
            if len(points) >= 2:
                curve = shapely.LineString(points)
            else:
                continueCount += 1
                continue
            if not curve.is_simple: self_intersections += 1
            lenOfCurves += 1
            curves.append(curve)
            # total distances curve.length dosen't work
            for i in range(len(route)-1):
                totalDistance += self.tsp.distances[route[i]][route[i+1]]
            totalDistance += self.tsp.distances[self.depotIndex][route[0]]
            totalDistance += self.tsp.distances[route[-1]][self.depotIndex]

            # totalDistance += self.getRouteDistance(route)
            #  'geom_type',
            #  'geometryType',

        for i in range(len(curves)-1):
            for j in range(i+1, len(curves)):
                ret = curves[i].crosses(curves[j])
                if ret:
                    intersections += 1

                # if bool(ret): # empty
                #     pass
                # elif isinstance(ret, shapely.MultiPoint):
                #     ret = list(ret.geoms)
                #     intersections += len(ret)
                # elif isinstance(ret, shapely.Point):
                #     intersections += 1
                # elif isinstance(ret, shapely.LineString):
                #     ret = list(ret.coords)
                #     intersections += len(ret)

        total = intersections + self_intersections
        # lenOfCurves len is not self.numOfVehicles
        return totalDistance/lenOfCurves, intersections, self_intersections, continueCount/self.numOfVehicles


    def plotData(self, indices):
        """breaks the list of indices into separate routes and plot each route in a different color

        :param indices: A list of ordered indices describing the combined routes
        :return: the resulting plot
        """

        # plot th ecities of the underlying TSP:
        plt.scatter(*zip(*self.tsp.locations), marker='.', color='red')

        # mark the depot location with a large 'X':
        d = self.tsp.locations[self.depotIndex]
        plt.plot(d[0], d[1], marker='x', markersize=10, color='green')

        # break the indices to separate routes and plot each route in a different color:
        routes = self.getRoutes(indices)
        color = iter(plt.cm.rainbow(np.linspace(0, 1, self.numOfVehicles)))
        for route in routes:
            route = [self.depotIndex] + route + [self.depotIndex]
            stops = [self.tsp.locations[i] for i in route]
            plt.plot(*zip(*stops), linestyle='-', color=next(color))

        return plt

    # def crimeaPloting(self, indices):
    #     import pandas as pd
    #     import plotly.graph_objects as go
    #     import re
    #     # Загрузка данных
    #     df = self.tsp.df
    #     df['address_short'] = df['address'].apply(lambda city: re.search(r'г .*', city).group(0) if pd.notnull(city) else city)
    #     di = self.depotIndex
    #     d = self.tsp.locations[di]
    #
    #     # Создание базовой карты с точками для каждого города
    #     fig = go.Figure()
    #
    #     # Добавляем точки на карту
    #     fig.add_trace(go.Scattergeo(
    #         lon=df['geo_lon'],
    #         lat=df['geo_lat'],
    #         text=df['address_short'],
    #         hovertemplate='<b>%{text}</b><br>Population: %{marker.size}',  # Настраиваем hover
    #         hoverinfo='text', # ['lon', 'lat', 'location', 'text', 'name'] joined with '+' characters
    #         mode='markers+text',
    #         showlegend=False,
    #         marker=dict(size=6, color='red',
    #                     symbol='circle'),  # Выберите желаемый значок, например, 'circle', 'star', 'diamond'
    #         textposition="top center",
    #
    #     ))
    #
    #     # Добавляем одиночную точку
    #     fig.add_trace(go.Scattergeo(
    #         lon=[df['geo_lon'].iloc[di]],
    #         lat=[df['geo_lat'].iloc[di]],
    #         text="Гараж",  # Текст для отображения
    #         mode='markers+text',
    #         marker=dict(
    #             size=15,
    #             color='black',
    #             symbol='x',
    #             line=dict(
    #                 color='yellow',  # Цвет границы
    #                 width=2  # Ширина границы
    #             )
    #             # Можно выбрать любой символ
    #         ),
    #         textposition="top center"
    #     ))
    #     routes = self.getRoutes(indices)
    #     # colors = plt.cm.tab10(np.linspace(0, 1, self.numOfVehicles))
    #     colors = plt.cm.gist_rainbow(np.linspace(0, 1, self.numOfVehicles))
    #     # Проходим по маршрутам
    #     for ii, route in enumerate(routes):
    #         # Добавляем индекс депо в начало и конец маршрута
    #         route = [self.depotIndex] + route + [self.depotIndex]
    #         print(route, 'route')
    #         # Добавляем линии между городами
    #         for i_ in range(len(route) - 1):
    #             i = route[i_]
    #             i_next = route[i_ + 1]
    #             print(i, i_next, self.tsp.citiesNames[i], self.tsp.citiesNames[i_next])
    #
    #             # Получаем цвет для текущего маршрута
    #             color = colors[ii]  # Выбор цвета по индексу
    #
    #             # Добавляем линию на карту
    #             fig.add_trace(go.Scattergeo(
    #                 lon=[df['geo_lon'].iloc[i], df['geo_lon'].iloc[i_next]],
    #                 lat=[df['geo_lat'].iloc[i], df['geo_lat'].iloc[i_next]],
    #                 mode='lines',
    #                 showlegend=False,
    #                 line=dict(width=1,
    #                           color=f'rgba({int(color[0] * 255)}, {int(color[1] * 255)}, {int(color[2] * 255)}, 1)')
    #                 # Преобразование в формат RGBA
    #             ))
    #
    #     # # break the indices to separate routes and plot each route in a different color:
    #     # routes = self.getRoutes(indices)
    #     # color = iter(plt.cm.rainbow(np.linspace(0, 1, self.numOfVehicles)))
    #     # for route in routes:
    #     #     route = [self.depotIndex] + route + [self.depotIndex]
    #     #
    #     #
    #     #     # stops = [self.tsp.locations[i] for i in route]
    #     #     # plt.plot(*zip(*stops), linestyle='-', color=next(color))
    #     #
    #     #
    #     #     # Добавляем линии между городами
    #     #     for i_ in range(len(route)-1):
    #     #         i = route[i_]
    #     #         i_next = route[i_+1]
    #     #         fig.add_trace(go.Scattergeo(
    #     #             lon=[df['geo_lon'].iloc[i], df['geo_lon'].iloc[i_next]],
    #     #             lat=[df['geo_lat'].iloc[i], df['geo_lat'].iloc[i_next]],
    #     #             mode='lines',
    #     #             showlegend=False,
    #     #             line=dict(width=1, color=f'rgba{tuple((color[0], color[1], color[2], 1))}')  # Преобразование в формат RGBA
    #     #     ))
    #     # for i in range(len(df) - 1):
    #     #     fig.add_trace(go.Scattergeo(
    #     #         lon=[df['geo_lon'].iloc[i], df['geo_lon'].iloc[i + 1]],
    #     #         lat=[df['geo_lat'].iloc[i], df['geo_lat'].iloc[i + 1]],
    #     #         mode='lines',
    #     #         line=dict(width=2, color='blue')
    #     #     ))
    #
    #     # Настройка карты
    #     fig.update_geos(
    #         projection_type="winkel tripel",
    #         center=dict(lat=44.95, lon=34.1),  # Центр Крыма
    #         lataxis_range=[44, 47],  # Установить диапазон широты
    #         lonaxis_range=[32, 37]  # Установить диапазон долготы
    #     )
    #
    #     fig.update_layout(
    #         title="Карта Крыма с городами и линиями",
    #         geo=dict(
    #             scope='europe',
    #             landcolor="rgba(144, 238, 144, 0.5)",
    #             coastlinecolor="blue",
    #             lakecolor='cyan',
    #             oceancolor='cyan',
    #             rivercolor='cyan',
    #             showcoastlines=True,
    #             showcountries=True,
    #             showframe=True,
    #             showlakes=True,
    #             showland=True,
    #             showocean=True,
    #             showrivers=True,
    #         )
    #     )
    #     return fig
    #     # fig.show()


    def crimeaPloting(self, indices):
        import pandas as pd
        import plotly.graph_objects as go
        import re
        import matplotlib.pyplot as plt
        import numpy as np

        # Загрузка данных
        df = self.tsp.df
        df['address_short'] = df['address'].apply(
            lambda city: re.search(r'г .*', city).group(0) if pd.notnull(city) else city)
        di = self.depotIndex
        d = self.tsp.locations[di]

        # Создание базовой карты с точками для каждого города
        fig = go.Figure()

        # Добавляем точки на карту
        fig.add_trace(go.Scattergeo(
            lon=df['geo_lon'],
            lat=df['geo_lat'],
            text=df['address_short'],
            hovertemplate='<b>%{text}</b><br>Population: %{marker.size}',  # Настраиваем hover
            hoverinfo='text',
            mode='markers+text',
            # showlegend=False,
            showlegend=True,
            marker=dict(size=6, color='red', symbol='circle'),
            textposition="top center",
        ))

        # Добавляем точку для депо
        fig.add_trace(go.Scattergeo(
            lon=[d[1]],
            lat=[d[0]],
            text="Гараж",
            mode='markers+text',
            marker=dict(size=12, color='black', symbol='x', line=dict(color='yellow', width=2)),
            textposition="top center"
        ))

        # Подготовка цветов для маршрутов
        # colors = plt.cm.rainbow(np.linspace(0, 1, self.numOfVehicles))
        # colors = plt.cm.tab10(np.linspace(0, 1, self.numOfVehicles))
        colors = plt.cm.gist_rainbow(np.linspace(0, 1, self.numOfVehicles))

        # Проходим по маршрутам
        for idx, route in enumerate(self.getRoutes(indices)):
            route = [self.depotIndex] + route + [self.depotIndex]
            print(f'route{idx+1}', route)
            print(f'route{idx+1}', [self.tsp.citiesNames[city_index] for city_index in route])
            color = colors[idx % len(colors)]
            rgba_color = f'rgba({int(color[0] * 255)}, {int(color[1] * 255)}, {int(color[2] * 255)}, 1)'

            for i_ in range(len(route) - 1):
                i, i_next = route[i_], route[i_ + 1]

                # Добавляем линию на карту
                fig.add_trace(go.Scattergeo(
                    lon=[df['geo_lon'].iloc[i], df['geo_lon'].iloc[i_next]],
                    lat=[df['geo_lat'].iloc[i], df['geo_lat'].iloc[i_next]],
                    mode='lines',
                    showlegend=False,
                    line=dict(width=1, color=rgba_color)
                ))

        # Настройка карты
        fig.update_geos(
            projection_type="winkel tripel",
            center=dict(lat=44.95, lon=34.1),
            lataxis_range=[44, 47],
            lonaxis_range=[32, 37]
        )

        fig.update_layout(
            title="Карта Крыма с городами и линиями",
            geo=dict(
                scope='europe',
                landcolor="rgba(144, 238, 144, 0.5)",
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

        fig.show()  # Отображение графика
        return fig

def main():
    # create a problem instance:
    vrp = VehicleRoutingProblem("crimea_cities", 3, 5)

    # generate random solution and evaluate it:
    randomSolution = random.sample(range(len(vrp)), len(vrp))
    print("random solution = ", randomSolution)
    print("route breakdown = ", vrp.getRoutes(randomSolution))
    print("max distance = ", vrp.getMaxDistance(randomSolution))

    # plot the solution:
    # plot = vrp.plotData(randomSolution)
    plot = vrp.crimeaPloting(randomSolution)
    plot.show()


if __name__ == "__main__":
    main()

