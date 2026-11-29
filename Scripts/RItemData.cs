using Godot;
using System;

[GlobalClass]
public partial class RItemData : Resource
{
	[Export] public string id {get; set;} = "";
	[Export] public string name {get; set;} = "";
	[Export] public string description {get; set;} = "";
	
	[Export] public bool stackable {get; set;} = true;
	[Export] public int uses {get; set;} = 1;
	
	[Export] public int value {get; set;} = 1;
	
	[Export] public bool projectorUsable {get; set;} = true;
	[Export] public bool familiarUsable {get; set;} = true;
	
	[Export] public bool fieldUsable {get; set;} = true;
	[Export] public bool battleUsable {get; set;} = true;
	
	[Export] public bool restoreOnRest {get; set;} = true;
	[Export] public bool breakWhenEmpty {get; set;} = false;
	
	[Export] public TargetPattern itemPattern {get; set;} = TargetPattern.OneAlly;
	
	[Export] public bool isMagicalDefense {get; set;} = false;
	[Export] public int power {get; set;} = 0;
	[Export] public float splashFactor {get; set;} = 0f;
	[Export] public bool overwhelming {get; set;} = false;
	
	[Export] public int healPower {get; set;} = 0;
	[Export] public float defenseFactorOnTarget {get; set;} = 1f;
	
	[Export] public StatEffect statEffect {get; set;} = StatEffect.None;
	[Export] public int statMod {get; set;} = 0;
	[Export] public int pAttackMod {get; set;} = 0;
	[Export] public int mAttackMod {get; set;} = 0;
	[Export] public int pDefenseMod {get; set;} = 0;
	[Export] public int mDefenseMod {get; set;} = 0;
	[Export] public int speedMod {get; set;} = 0;
	[Export] public float modChance {get; set;} = 0f;
	
	public string FormatDescription()
	{
		System.Collections.Generic.List<string> lines = new();
		
		if (!string.IsNullOrEmpty(name))
		{
			lines.Add(name);
		}
		
		lines.Add($"Usable on Projector: {(projectorUsable ? "Yes" : "No")}\nUsable on Familiar: {(familiarUsable ? "Yes" : "No")}");
		
		lines.Add($"Usable in field: {(fieldUsable ? "Yes" : "No")}\nUsable in battle: {(battleUsable ? "Yes" : "No")}");
		
		if (battleUsable && itemPattern != TargetPattern.None)
		{
			lines.Add($"Target: {TargetLabel()}");
		}
		
		lines.Add($"Value: {value}");
		
		if (power > 0f)
		{
			System.Collections.Generic.List<string> sublines = new();
			
			sublines.Add(isMagicalDefense ? "Defense: Magical" : "Defense: Physical");
			
			sublines.Add("");
			
			sublines.Add($"Power: {power}");
			
			if (splashFactor > 0f)
			{
				sublines.Add($"Splash: {splashFactor:0.0}");
			}
			
			if (overwhelming)
			{
				sublines.Add("Overwhelming");
			}
			
			lines.Add(string.Join("\n", sublines));
		}
		
		if (healPower > 0f)
		{
			lines.Add($"Healing: {healPower}");
		}
		
		if (defenseFactorOnTarget != 1f)
		{
			lines.Add($"Target Defense: {defenseFactorOnTarget:0.0}");
		}
		
		if (!string.IsNullOrEmpty(description))
		{
			lines.Add(description);
		}
		
		/*if (statEffect != StatEffect.None)
		{
			System.Collections.Generic.List<string> sublines = new();
			
			sublines.Add($"Stat bonuses to {StatLabel()}");
			sublines.Add($"Bonus factor: {statMod}");
			
			lines.Add(string.Join("\n", sublines));
		}*/
		
		if (HasStatMods())
		{
			System.Collections.Generic.List<string> sublines = new();
			
			if (pAttackMod != 0)
			{
				string plus = pAttackMod > 0 ? "+" : "";
				sublines.Add($"P. Attack:  {plus}{pAttackMod}");
			}
			
			if (mAttackMod != 0)
			{
				string plus =mAttackMod > 0 ? "+" : "";
				sublines.Add($"M. Attack:  {plus}{mAttackMod}");
			}
			
			if (pDefenseMod != 0)
			{
				string plus = pDefenseMod > 0 ? "+" : "";
				sublines.Add($"P. Defense: {plus}{pDefenseMod}");
			}
			
			if (mDefenseMod != 0)
			{
				string plus = mDefenseMod > 0 ? "+" : "";
				sublines.Add($"M. Defense: {plus}{mDefenseMod}");
			}
			
			if (speedMod != 0)
			{
				string plus = speedMod > 0 ? "+" : "";
				sublines.Add($"Speed:      {plus}{speedMod}");
			}
			
			sublines.Add($"Chance: {modChance * 100:0}%");
			
			lines.Add(string.Join("\n", sublines));
		}
		
		return string.Join("\n\n", lines);
	}
	
	public bool HasStatMods() => pAttackMod != 0 || mAttackMod != 0 || pDefenseMod != 0 || mDefenseMod != 0 || speedMod != 0;
	
	string TargetLabel() => itemPattern switch
	{
		TargetPattern.OneAlly => "Ally",
		TargetPattern.OneEnemy => "Enemy",
		TargetPattern.AllAllies => "All Allies",
		TargetPattern.AllEnemies => "All Enemies",
		TargetPattern.AllUnits => "All Units",
		_ => "None"
	};
	
	string StatLabel() => statEffect switch
	{
		StatEffect.PAttack => "Physical Attack",
		StatEffect.MAttack => "Magical Attack",
		StatEffect.PDefense => "Physical Defense",
		StatEffect.MDefense => "Magical Defense",
		StatEffect.Speed => "Speed",
		StatEffect.AllAttack => "Attack Stats",
		StatEffect.AllDefense => "Defense Stats",
		StatEffect.AllPhysical => "Physical Stats",
		StatEffect.AllMagical => "Magical Stats",
		StatEffect.AllStats => "All Stats",
		_ => "None"
	};
}
