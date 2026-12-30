import re

with open('FINAL_Tempe_Heat_Equity_10min_Slideshow.qmd', 'r') as f:
    content = f.read()

# 1. Backgrounds to black
content = re.sub(r'data-background-color="[^"]+"', 'data-background-color="#000000"', content)
content = re.sub(r'data-background-color:\s*"[^"]+"', 'data-background-color: "#000000"', content)

# 2. IAF cards to purpleish (.card-accent-indigo, color: #a5b4fc;)
# 3. Criterion cards to yellowish (.card-accent-amber, color: #fbbf24;)
# I need to match specific titles and change their column classes and title styles.

def modify_card(content, title_keyword, new_col_class, new_color):
    # Find the column containing the card title
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if title_keyword in line and '[{' not in line: # it's a title
            # Look backwards for the column definition
            for j in range(i-1, max(0, i-5), -1):
                if '::: {.column' in lines[j]:
                    # Replace whatever card class it has with the new one
                    lines[j] = re.sub(r'\.card(?:-accent-[a-z]+)?', f'.{new_col_class}', lines[j])
                    break
            # Add or replace the style in the title
            if '{.card-title' in lines[i]:
                if 'style=' in lines[i]:
                    lines[i] = re.sub(r'style="color:\s*#[a-fA-F0-9]+;"', f'style="color: {new_color};"', lines[i])
                else:
                    lines[i] = lines[i].replace('{.card-title}', f'{{.card-title style="color: {new_color};"}}')
    return '\n'.join(lines)

content = modify_card(content, 'The Tempe Heat Crisis (IAF Domain I)', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'Council Priority: Sustainable Growth', 'card-accent-amber', '#fbbf24')
content = modify_card(content, 'The Core Analytics Question', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'Success Measures & Evaluation', 'card-accent-indigo', '#a5b4fc') # Wait, this might share column
content = modify_card(content, 'Inputs, Outputs & Scope Boundaries', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'Initial Flawed Model Output', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'Root Cause & The Surgical Fix', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'Empirical Findings & Key Takeaway', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'The Desert Microclimate Paradox', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'Living Understory & Alley Quality', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'The 4-Part Matched Toolkit', 'card-accent-indigo', '#a5b4fc')
content = modify_card(content, 'Solution Life Cycle & AI Leadership', 'card-accent-indigo', '#a5b4fc')

content = modify_card(content, 'Demonstrated Findings vs. Projected', 'card-accent-amber', '#fbbf24')
content = modify_card(content, 'Actionable Recommendations & Limitations', 'card-accent-amber', '#fbbf24')
content = modify_card(content, 'Team Learning Reflections', 'card-accent-amber', '#fbbf24')
content = modify_card(content, 'Turnkey Open Science Deliverables', 'card-accent-amber', '#fbbf24')


with open('FINAL_Tempe_Heat_Equity_10min_Slideshow.qmd', 'w') as f:
    f.write(content)
