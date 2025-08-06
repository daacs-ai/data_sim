import pandas as pd
import random
import uuid
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()


# Config
NUM_PROJECTS = 5
NUM_TRIALS = 20
NUM_FIELDS = 30
NUM_USERS = 10
NUM_SEEDS = 15
NUM_OBSERVATIONS = 50

# 1. Projects
projects = pd.DataFrame([{
    "project_id": str(uuid.uuid4()),
    "project_objective": fake.sentence(),
    "segment": fake.word(),
    "sub_segment": fake.word()
} for _ in range(NUM_PROJECTS)])

# 2. Users
users = pd.DataFrame([{
    "user_id": str(uuid.uuid4()),
    "name": fake.name()
} for _ in range(NUM_USERS)])

# 3. Seeds
seeds = pd.DataFrame([{
    "entity_id": str(uuid.uuid4()),
    "accession_source": fake.word()
} for _ in range(NUM_SEEDS)])

# 4. Fields
fields = pd.DataFrame([{
    "plot_id": str(uuid.uuid4()),
    "field_location": fake.city(),
    "region": fake.state(),
    "user_id": random.choice(users["user_id"]),  # Add user_id for Field->User relationship
    "trial_id": None  # Will be set when trials are created
} for _ in range(NUM_FIELDS)])

# 5. Trials (linked to Projects and Seeds)
trials = pd.DataFrame([{
    "trial_id": str(uuid.uuid4()),
    "project_id": random.choice(projects["project_id"]),
    "trial_type": fake.word(),
    "design_type": fake.word(),
    "year_of_trial": random.randint(2020, 2025),
    "entries": random.randint(10, 50),  # Add missing attribute
    "season": random.choice(["Spring", "Summer", "Fall", "Winter"]),  # Add missing attribute
    "replications": random.randint(2, 5),  # Add missing attribute
    "locations": random.randint(1, 3),  # Add missing attribute
    "accession_source": random.choice(seeds["entity_id"]),  # Use entity_id instead of accession_source for relationship
    "traits_to_be_captured": fake.sentence(),  # Add missing attribute
    "field_design": random.choice(["RCBD", "CRD", "LSD"]),  # Add missing attribute
    "field_ids": random.sample(list(fields["plot_id"]), k=3),
    "user_id": random.choice(users["user_id"])
} for _ in range(NUM_TRIALS)])

# Update fields with trial_id for the Field->Trial relationship
for trial in trials.itertuples():
    for field_id in trial.field_ids:
        field_idx = fields[fields['plot_id'] == field_id].index
        if len(field_idx) > 0:
            fields.loc[field_idx[0], 'trial_id'] = trial.trial_id

# 6. Activities: Create Project, Create Trial, Close Trial, Promote Entries, Record Observations, Plant, Harvest
def simulate_activities():
    activity_log = []
    
    # Create Project activities
    for project in projects.itertuples():
        activity_log.append({
            "activity": "Create Project",
            "project_id": project.project_id,
            "user_id": random.choice(users["user_id"]),
            "timestamp": fake.date_time_between(start_date='-3y', end_date='-2y')
        })
    
    for trial in trials.itertuples():
        # Create Trial
        activity_log.append({
            "activity": "Create Trial",
            "trial_id": trial.trial_id,
            "user_id": trial.user_id,
            "timestamp": fake.date_time_between(start_date='-2y', end_date='-1y')
        })
        
        # Promote Entries (for some trials)
        if random.random() > 0.5:
            activity_log.append({
                "activity": "Promote Entries",
                "trial_id": trial.trial_id,
                "user_id": trial.user_id,
                "timestamp": fake.date_time_between(start_date='-1y', end_date='-6m')
            })
        
        # Close Trial
        activity_log.append({
            "activity": "Close Trial",
            "trial_id": trial.trial_id,
            "user_id": trial.user_id,
            "trial_status": random.choice(["completed", "failed"]),
            "timestamp": fake.date_time_between(start_date='-1y', end_date='now')
        })

        # Field activities
        for field_id in trial.field_ids:
            user_id = random.choice(users["user_id"])
            
            # Plant Seeds
            activity_log.append({
                "activity": "Plant Seeds",
                "trial_id": trial.trial_id,
                "plot_id": field_id,
                "location_id": field_id,  # Add location_id attribute
                "user_id": user_id,
                "timestamp": fake.date_time_between(start_date='-1y', end_date='-6m')
            })
            
            # Harvest Plants
            activity_log.append({
                "activity": "Harvest Plants",
                "trial_id": trial.trial_id,
                "plot_id": field_id,
                "location_id": field_id,  # Add location_id attribute
                "user_id": user_id,
                "timestamp": fake.date_time_between(start_date='-6m', end_date='now')
            })
            
            # Record Trait Observations
            for _ in range(random.randint(1, 3)):
                activity_log.append({
                    "activity": "Record Trait Observations",
                    "trial_id": trial.trial_id,
                    "plot_id": field_id,
                    "user_id": user_id,
                    "observation_id": str(uuid.uuid4()),  # Add observation_id attribute
                    "observation_to_be_recorded_at": fake.date_time_between(start_date='-6m', end_date='now'),  # Add observation_to_be_recorded_at attribute
                    "timestamp": fake.date_time_between(start_date='-6m', end_date='now')
                })
            
            # Record Other Observations (for some fields)
            if random.random() > 0.7:
                activity_log.append({
                    "activity": "Record Other Observations",
                    "trial_id": trial.trial_id,
                    "plot_id": field_id,
                    "user_id": user_id,
                    "observation_id": str(uuid.uuid4()),  # Add observation_id attribute
                    "timestamp": fake.date_time_between(start_date='-6m', end_date='now')
                })
    
    return pd.DataFrame(activity_log)

activities = simulate_activities()

# Preview
print("Projects:", projects.shape)
print("Trials:", trials.shape)
print("Fields:", fields.shape)
print("Users:", users.shape)
print("Seeds:", seeds.shape)
print("Activities:", activities.shape)

# Optionally save to CSVs
projects.to_csv("projects.csv", index=False)
trials.to_csv("trials.csv", index=False)
fields.to_csv("fields.csv", index=False)
users.to_csv("users.csv", index=False)
seeds.to_csv("seeds.csv", index=False)
activities.to_csv("activities_log.csv", index=False)