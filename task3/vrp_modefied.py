from deap import base
from deap import creator
from deap import tools

import random
import array

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

import vrp
import elitism
import time

# set the random seed:
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# create the desired vehicle routing problem using a traveling salesman problem instance:
TSP_NAME = "crimea_cities"
NUM_OF_VEHICLES = 4
# DEPOT_LOCATION = 12
DEPOT_LOCATION = 1
vrp = vrp.VehicleRoutingProblem(TSP_NAME, NUM_OF_VEHICLES, DEPOT_LOCATION)

# Genetic Algorithm constants:
POPULATION_SIZE = 1000
P_CROSSOVER = 0.9  # probability for crossoverЁ11
P_MUTATION = 0.2  # probability for mutating an individual
MAX_GENERATIONS = 1000

HALL_OF_FAME_SIZE = 250

toolbox = base.Toolbox()

# define a single objective, minimizing fitness strategy:
creator.create("FitnessMin", base.Fitness, weights=(-1.0, ))

# create the Individual class based on list of integers:
creator.create("Individual", array.array, typecode='i', fitness=creator.FitnessMin)

# create an operator that generates randomly shuffled indices:
toolbox.register("randomOrder", random.sample, range(len(vrp)), len(vrp))

# create the individual creation operator to fill up an Individual instance with shuffled indices:
toolbox.register("individualCreator", tools.initIterate, creator.Individual, toolbox.randomOrder)

# create the population creation operator to generate a list of individuals:
toolbox.register("populationCreator", tools.initRepeat, list, toolbox.individualCreator)


# fitness calculation - compute the max distance that the vehicles covered
# for the given list of cities represented by indices:
def vrpDistance(individual):
    # return vrp.getMaxDistance(individual),  # return a tuple
    # avgDistance, intersections, self_intersections = vrp.findIntersections(individual)
    # avgDistance, intersections, self_intersections, reward = vrp.fastFindIntersections(individual)
    # total = 100*intersections + 0*self_intersections + 500*reward
    #
    # return avgDistance + total,   # return a tuple
    # return vrp.getTotalDistance(individual),  # return a tuple
    return vrp.getAvgDistance(individual),    # return a tuple
    # dist = vrp.getAllDistance(individual)
    # dist.sort(reverse=True)
    # return dist[0]+dist[1],



toolbox.register("evaluate", vrpDistance)

# Genetic operators:
toolbox.register("select", tools.selTournament, tournsize=2)
# from functools import partial
# toolbox.register("select", tools.selNSGA2) # multiple weights
toolbox.register("mutate", tools.mutShuffleIndexes, indpb=3/len(vrp))
toolbox.register("mate", tools.cxUniformPartialyMatched, indpb=3/len(vrp))
# toolbox.register("mate", tools.cxOrdered, indpb=2.0/len(vrp))


# Genetic Algorithm flow:
def main():
    start_time = time.time()
    # create initial population (generation 0):
    population = toolbox.populationCreator(n=POPULATION_SIZE)

    # define the hall-of-fame object:
    hof = tools.HallOfFame(HALL_OF_FAME_SIZE)

    # prepare the statistics object:
    stats = tools.Statistics(lambda ind: ind.fitness.values)
    stats.register("min", np.min)
    stats.register("max", np.max)
    stats.register("avg", np.mean)
    stats.register("std", np.std)
    stats.register("max_hof", lambda x: hof[-1].fitness.values[0])
    stats.register("min_hof", lambda x: hof[0].fitness.values[0])
    stats.register("avg_hof", lambda x: np.mean([ind.fitness.values[0] for ind in hof]))

    stats.register("max_dist_best_hof", lambda x: vrp.getMaxDistance(hof.items[0]))
    stats.register("total_dist_best_hof", lambda x: vrp.getTotalDistance(hof.items[0]))
    # stats.register("avg_dist_best_hof", lambda x: vrp.getTotalDistance(hof.items[0])/NUM_OF_VEHICLES)
    stats.register("max_dist_mean_hof", lambda x: np.mean([vrp.getMaxDistance(ind) for ind in hof.items]))
    stats.register("max_std_dist_mean_hof", lambda x: np.std([vrp.getMaxDistance(ind) for ind in hof.items]))
    stats.register("total_dist_mean_hof", lambda x: np.mean([vrp.getTotalDistance(ind) for ind in hof.items]))
    stats.register("total_std_dist_mean_hof", lambda x: np.std([vrp.getTotalDistance(ind) for ind in hof.items]))
    # stats.register("avg_dist_mean_hof", lambda x: np.mean([vrp.getTotalDistance(ind) for ind in hof.items])/NUM_OF_VEHICLES)
    # stats.register("avg_std_dist_mean_hof", lambda x: np.std([vrp.getTotalDistance(ind) for ind in hof.items])/NUM_OF_VEHICLES)


    stats.register("all_dist_best_hof", lambda x: vrp.getAllDistance(hof.items[0]))
    stats.register("all_dist_hof", lambda x: np.mean([vrp.getAllDistance(ind) for ind in hof.items], 0))

    # perform the Genetic Algorithm flow with hof feature added:
    population, logbook = elitism.eaSimpleWithElitism(population, toolbox, cxpb=P_CROSSOVER, mutpb=P_MUTATION,
                                              ngen=MAX_GENERATIONS, stats=stats, halloffame=hof, verbose=True)

    # population, logbook = elitism.eaSimpleWithElitismCustom(population, toolbox, cxpb=P_CROSSOVER, mutpb=P_MUTATION,
                                                      # ngen=MAX_GENERATIONS, stats=stats, halloffame=hof, verbose=True)

    # print best individual info:
    best = hof.items[0]
    print("-- Best Ever Individual = ", best)
    print("-- Best Ever Fitness = ", best.fitness.values[0])

    print("-- Route Breakdown = ", vrp.getRoutes(best))
    print("-- total distance = ", vrp.getTotalDistance(best))
    print("-- max distance = ", vrp.getMaxDistance(best))
    print("elapsed time is", time.time() - start_time)

    # plot best solution:
    plt.figure(1)
    vrp.plotData(best)

    # plot statistics:
    minFitnessValues, meanFitnessValues, maxFitnessValues, stdFitnessValues, max_hof, min_hof, avg_hof = logbook.select("min", "avg", "max", "std", "max_hof", "min_hof", "avg_hof")
    minFitnessValues = np.asarray(minFitnessValues)
    meanFitnessValues = np.asarray(meanFitnessValues)
    maxFitnessValues = np.asarray(maxFitnessValues)
    stdFitnessValues = np.asarray(stdFitnessValues)
    max_hof = np.asarray(max_hof)
    min_hof = np.asarray(min_hof)
    avg_hof = np.asarray(avg_hof)

    plt.figure(2)
    sns.set_style("whitegrid")
    plt.plot(minFitnessValues, color='red', label='min', linewidth=10, alpha=0.1)
    plt.plot(meanFitnessValues, color='green', label='mean')
    plt.plot(max_hof, label='max_hof', color='orchid',)
    plt.plot(min_hof, label='min_hof', color='darkorange',linewidth=1.5, linestyle='dashed')
    plt.plot(avg_hof, label='avg_hof', color='brown',)
    # plt.plot(maxFitnessValues, color='blue', label='max')

    # lower_bound = np.maximum(meanFitnessValues - stdFitnessValues, minFitnessValues)

    # plt.fill_between(np.arange(len(maxFitnessValues)), lower_bound, meanFitnessValues + stdFitnessValues, color='darkviolet',
    #                  label='area', alpha=0.5)

    # plt.fill_between(np.arange(len(minFitnessValues)), lower_bound, meanFitnessValues,
    plt.fill_between(np.arange(len(min_hof)), min_hof, max_hof,
                     color='lime',
                     label='area between min and mean fitness value', alpha=0.3)

    # plt.plot(meanFitnessValues + stdFitnessValues, color='deeppink', label='max')
    # plt.plot(meanFitnessValues - stdFitnessValues, color='darkviolet', label='min')
    plt.xlabel('Generation')
    plt.ylabel('Min / Average Fitness')
    plt.title('Min and Average fitness over Generations')
    plt.legend()
    # show both plots:

    plt.figure(3)

    maxFitnessValues, totalFitnessValues, max_hof, total_hof = logbook.select(
        "max_dist_best_hof", "total_dist_best_hof", "max_dist_mean_hof", "total_dist_mean_hof")
    sns.set_style("whitegrid")
    plt.plot(maxFitnessValues, color='red', label='best max dist')
    plt.plot(totalFitnessValues, color='lime', label='best total dist')
    plt.plot(max_hof, color='cyan', label='hof max dist')
    plt.plot(total_hof, color='sandybrown', label='hof total dist')
    plt.xlabel('Generation')
    plt.ylabel('Min / Average Distances')
    plt.title('Info about traveled distances over generations')
    plt.legend(fontsize='small', title='info', title_fontsize='medium')
    # show both plots:

    plt.figure(4)
    colors = plt.cm.tab20(np.linspace(0, 1, NUM_OF_VEHICLES))
    all1, all2 = logbook.select('all_dist_best_hof', 'all_dist_hof')
    all1 = np.array(all1)
    all2 = np.array(all2)

    for i, color in enumerate(colors):
        # plt.plot(all1[:, i], color=color, label=f'best auto = {i}', linestyle='--', alpha=0.5)
        plt.plot(all1[:, i], color=color, linestyle='--', alpha=0.3)
        plt.plot(all2[:, i], color=color) # label=f'avg hof auto = {i}'

    plt.plot([], [], color=color, label=f'avg hof auto', linewidth=5)
    # plt.fill_between([], [], color='red',alpha=0.2, label=f'best auto', linewidth=5, linestyle='--')
    # plt.fill_between([], [], color='blue',alpha=0.2, label=f'avg population auto', linewidth=5, linestyle='-.')
    # plt.fill_between([], [], color='blue',alpha=0.2, label=f'avg hof auto', linewidth=5, linestyle='-')

    plt.xlabel('Generation')
    plt.ylabel('Min / Average Distances')
    plt.title('Info about traveled distances over generations by each auto')
    plt.legend(fontsize='small', title='info about car park', title_fontsize='medium')
    # show both plots:

    plt.figure(5)
    colors = plt.cm.tab20(np.linspace(0, 1, NUM_OF_VEHICLES))

    for i, color in enumerate(colors):
        plt.plot(all1[:, i], color=color, label=f'auto n={i}')

    plt.plot([], [], color=color, label=f'avg hof auto', linewidth=5)

    plt.xlabel('Generation')
    plt.ylabel('Distances')
    plt.title('Info about traveled distances over generations by each auto')
    plt.legend(fontsize='small', title='info about car park', title_fontsize='medium')
    # show both plots:

    # plt.show()

    plt.figure(6)
    vrp.crimeaPloting(best)

    plt.show()


if __name__ == "__main__":
    main()

