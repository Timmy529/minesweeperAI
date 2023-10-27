import matplotlib.pyplot as plt
import json

with open("results.json", "r") as json_file:
    json_results = json.load(json_file)
    basic_results = json_results["basic_results"]
    state_space_results = json_results["state_space_results"]
    density_results = json_results["density_results"]

    # Stats on Difficulty

    basic_ratio_points = []
    basic_runtime_points = []
    basic_unrevealed_points = []
    basic_flagged_points = []
    for num in range(len(basic_results)):
        basic_ratio_points.append((basic_results[num]['ratio'] * 100, num))
        if basic_results[num]['avg_runtime'] != 0:
            basic_runtime_points.append((basic_results[num]['avg_runtime'], num))
        unrevealed_percent = (basic_results[num]['avg_unrevealed'] * 100) / (
                basic_results[num]['rows'] * basic_results[num]['cols'])
        basic_unrevealed_points.append((unrevealed_percent, num))
        flagged_percent = (basic_results[num]['avg_flagged'] * 100) / basic_results[num]['bombs']
        basic_flagged_points.append((flagged_percent, num))

    # Separate the x and y coordinates
    x1, y1 = zip(*basic_ratio_points)
    x2, y2 = zip(*basic_runtime_points)
    x3, y3 = zip(*basic_unrevealed_points)
    x4, y4 = zip(*basic_flagged_points)

    # Create a line plot
    plt.plot(y1, x1, label='', color='blue')
    # Add labels and title
    plt.ylabel('Win/Loss %')
    plt.xlabel('Difficulty')
    plt.title('Difficulty & Win/Loss Ratio')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Create a line plot
    plt.plot(y2, x2, label='', color='red')
    # Add labels and title
    plt.ylabel('Runtime(seconds)')
    plt.xlabel('Difficulty')
    plt.title('Difficulty & Runtime')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Create a line plot
    #plt.plot(y3, x3, label='% unrevealed', color='blue')
    plt.plot(y4, x4, label='% flagged', color='red')

    # Add labels and title
    plt.ylabel('Progress %')
    plt.xlabel('Difficulty')
    plt.title('Difficulty & Progress')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Stats on Size

    state_space_ratio_points = []
    state_space_runtime_points = []
    state_space_unrevealed_points = []
    state_space_flagged_points = []
    for result in state_space_results:
        state_space_ratio_points.append((result['ratio'] * 100, result['rows'] * result['cols']))
        if result['avg_runtime'] != 0:
            state_space_runtime_points.append((result['avg_runtime'], result['rows'] * result['cols']))
        unrevealed_percent = (result['avg_unrevealed'] * 100) / (result['rows'] * result['cols'])
        state_space_unrevealed_points.append((unrevealed_percent, result['rows'] * result['cols']))
        flagged_percent = (result['avg_flagged'] * 100) / result['bombs']
        state_space_flagged_points.append((flagged_percent, result['rows'] * result['cols']))

    # Separate the x and y coordinates
    x1, y1 = zip(*state_space_ratio_points)
    x2, y2 = zip(*state_space_runtime_points)
    x3, y3 = zip(*state_space_unrevealed_points)
    x4, y4 = zip(*state_space_flagged_points)

    # Create a line plot
    plt.plot(y1, x1, label='', color='blue')
    # Add labels and title
    plt.ylabel('Win/Loss %')
    plt.xlabel('Number of Tiles')
    plt.title('Size & Win/Loss Ratio')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Create a line plot
    plt.plot(y2, x2, label='', color='red')
    # Add labels and title
    plt.ylabel('Runtime(seconds)')
    plt.xlabel('Number of Tiles')
    plt.title('Size & Runtime')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Create a line plot
    #plt.plot(y3, x3, label='% unrevealed', color='blue')
    plt.plot(y4, x4, label='% flagged', color='red')

    # Add labels and title
    plt.ylabel('Progress %')
    plt.xlabel('Number of Tiles')
    plt.title('Size & Progress')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Stats on Density

    density_ratio_points = []
    density_runtime_points = []
    density_unrevealed_points = []
    density_flagged_points = []
    for result in density_results:
        density = result['bombs'] * 100 / (result['rows'] * result['cols'])
        density_ratio_points.append((result['ratio'] * 100, density))
        if result['avg_runtime'] != 0:
            density_runtime_points.append((result['avg_runtime'], density))
        unrevealed_percent = (result['avg_unrevealed'] * 100) / (result['rows'] * result['cols'])
        density_unrevealed_points.append((unrevealed_percent, density))
        flagged_percent = (result['avg_flagged'] * 100) / result['bombs']
        density_flagged_points.append((flagged_percent, density))

    # Separate the x and y coordinates
    x1, y1 = zip(*density_ratio_points)
    x2, y2 = zip(*density_runtime_points)
    x3, y3 = zip(*density_unrevealed_points)
    x4, y4 = zip(*density_flagged_points)

    # Create a line plot
    plt.plot(y1, x1, label='', color='blue')
    # Add labels and title
    plt.ylabel('Win/Loss %')
    plt.xlabel('Density %')
    plt.title('Density & Win/Loss Ratio')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Create a line plot
    plt.plot(y2, x2, label='', color='red')
    # Add labels and title
    plt.ylabel('Runtime(seconds)')
    plt.xlabel('Density %')
    plt.title('Density & Runtime')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

    # Create a line plot
    #plt.plot(y3, x3, label='% unrevealed', color='blue')
    plt.plot(y4, x4, label='% flagged', color='red')

    # Add labels and title
    plt.ylabel('Progress %')
    plt.xlabel('Density %')
    plt.title('Density & Progress')

    # Display the plot
    plt.legend()
    plt.show()
    plt.clf()

