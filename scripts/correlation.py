import json
from statistics import correlation, linear_regression
import matplotlib.pyplot as plt

# Opens the schools JSON dataset with UTF-8 encoding
with open("public/data/schools.json", encoding ="utf-8") as file:
	schools = json.load(file)["schools"] # Extracts list of schools from JSON file

high_schools = [ # Makes a list of non-charter public high schools
		s for s in schools # iterates thru every school in the dataset
		if s["schoolType"] in [ # check whether the school belongs to either high school classification
			"High Schools (Public)", 
			"High Schools In 1 School Dist. (Public)"
		] 
		and s["charter"] == "N" # exclude charter schools
]

print("Total high schools:", len(high_schools)) # print the number of high schools that meet criteria

subjects = { # create a dictionary connecting each subject to its corresponding dataset field
		"English Language Arts": "elaDistanceFromStandard",
		"Mathematics": "mathDistanceFromStandard"
}

# makes a figure containing two graphs arranged side by side
fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)

for (name, field), ax in zip(subjects.items(), axes): # loops thru each subject name and its corresponding dataset field
	valid = [
		s for s in high_schools  
		if s["frpmEligibleShare"] is not None # exclude schools w/ missing frpm eligibility data
		and s[field] is not None # exclude schools w/ missing test scores for current subject
	]

	meal_eligibility = [ # creates a list containing each valid school's meal eligibility proportion
		s["frpmEligibleShare"] * 100 for s in valid # extracts the meal eligibility proportion from each school into a percentage
	]

	test_scores = [ # creates list containing each valid school's test perfomance
		s[field] for s in valid # extracts the test score for the current subject from each school
	]
	
	r = correlation(meal_eligibility, test_scores) # calculates the correlation between meal eligibility and test performance

	print(f"\nSubject: {name}")
	print(f"Schools analyzed: {len(valid)}")
	print(f"Pearson correlation: {r:.4f}")

	# creates a scatter plot where each dot represents a school
	ax.scatter(
		meal_eligibility,
        test_scores,
        color="#0F4662", 
        alpha=0.3,       # makes overlapping dots transparent
        s=15        
    )

    # calculates the slope and intercept of the linear trendline
	slope, intercept = linear_regression(
        meal_eligibility, test_scores
    )

    # finds the starting and ending x-coordinates of the trendline
	x_line = [
        min(meal_eligibility),
        max(meal_eligibility)
    ]

    # calculates the corresponding y-coordinates
	y_line = [
        slope * x + intercept for x in x_line
    ]

    # draws the orange linear trendline
	ax.plot(x_line, y_line, color="#B65D39", linewidth=3)

    # draws a dashed horizontal line at the state academic standard
	ax.axhline(0, color="gray", linestyle="--")

    # sets the graph title and displays the correlation coefficient
	ax.set_title(f"{name} (r = {r:.2f})")

	ax.set_xlabel("FRPM Eligibility (%)")
	ax.set_xlim(0, 100)
	ax.set_ylim(-310, 190)
	ax.grid(alpha=0.2)

axes[0].set_ylabel("Dashboard Distance from Standard (Points)")

# Adjusts spacing to prevent overlapping labels
plt.tight_layout()

# Saves the graphs as a high-resolution PNG image
plt.savefig("correlation_graphs.png", dpi=300, bbox_inches="tight")

# Opens a window displaying both graphs
plt.show()