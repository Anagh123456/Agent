import ToolDescriptions.readFile
import ToolDescriptions.writeFile
import ToolDescriptions.bash
import ToolDescriptions.searchSkill

tools_descriptions = [
    {"type": "openrouter:web_search"},
    ToolDescriptions.readFile.readFileDescription,
    ToolDescriptions.writeFile.writeFileDescription,
    ToolDescriptions.bash.bashDescription,
    ToolDescriptions.searchSkill.searchSkillDescription
]