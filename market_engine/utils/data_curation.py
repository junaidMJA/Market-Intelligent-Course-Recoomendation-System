import pandas as pd
import os
import json

def curate_skills(csv_path, output_path):
    """
    Filters a large skills CSV to find technical and engineering skills.
    """
    if not os.path.exists(csv_path):
        print(f"File not found: {csv_path}")
        return []

    # Load skills
    print("Loading skills.csv...")
    df = pd.read_csv(csv_path)
    
    # Basic cleaning
    df['Skill'] = df['Skill'].str.strip().str.strip('"').str.lower()
    df = df.dropna().drop_duplicates()

    # Define high-level tech categories to keep
    tech_keywords = [
        'python', 'javascript', 'java', 'react', 'node', 'aws', 'docker', 'kubernetes',
        'sql', 'nosql', 'mongodb', 'postgresql', 'machine learning', 'ai', 'data science',
        'devops', 'frontend', 'backend', 'fullstack', 'mobile', 'android', 'ios', 'flutter',
        'cloud', 'security', 'cyber', 'network', 'blockchain', 'git', 'ci/cd', 'test', 'qa',
        'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'typescript', 'angular', 'vue', 'django',
        'flask', 'fastapi', 'spring', 'laravel', 'express', 'css', 'html', 'sass', 'less',
        'bootstrap', 'tailwind', 'redux', 'graphql', 'rest api', 'microservices', 'linux',
        'ubuntu', 'windows server', 'azure', 'gcp', 'terraform', 'ansible', 'jenkins'
    ]

    print(f"Filtering {len(df)} skills...")
    
    # Filter: Keep skills that contain tech keywords or are very short (potential abbreviations)
    # or match a whitelist. This is a heuristic.
    filtered_df = df[df['Skill'].apply(lambda x: any(k in x for k in tech_keywords) or len(x) < 4)]
    
    skills_list = filtered_df['Skill'].tolist()
    
    # Deduplicate again cases like "python" and "python (programming language)" if they exist
    # For now, just return the list
    
    print(f"Extracted {len(skills_list)} candidate tech skills.")
    
    # Save to JSON for the engine to use
    with open(output_path, 'w') as f:
        json.dump(skills_list, f)
        
    return skills_list

if __name__ == "__main__":
    # Test path
    curate_skills(
        "c:/Recoomendation System/skills.csv",
        "c:/Recoomendation System/market_engine/seeds.json"
    )
