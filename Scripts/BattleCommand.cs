using Godot;
using System;

public abstract partial class BattleCommand : RefCounted
{
	public BattleSide sourceSide {get; set;}
	public object source {get; set;}
	public object target {get; set;}
	
	public float speedFactor {get; set;} = 1f;
	
	public bool isValid {get; set;} = true;
	
	public abstract void Execute(BattleManager battle);
	
	public virtual void Retarget(BattleManager battle)
	{
		
	}
}

public partial class SummonCommand : BattleCommand
{
	public RFamiliarInstance familiar {get; set;}
	public int slot {get; set;} = -1;
	
	public override void Execute(BattleManager battle)
	{
		string fName = string.IsNullOrEmpty(familiar?.nickname) ? (string.IsNullOrEmpty(familiar?.data?.name) ? "No name" : familiar.data.name) : familiar.nickname;
		battle.AppendBattleText($"Summoning {fName} into slot {slot}.");
		
		if (source is not Projector projector)
		{
			battle.AppendBattleText("Projector does not exist");
			return;
		}
		
		if (!sourceSide.HasOpenSlot())
		{
			battle.AppendBattleText("No slots available");
			return;
		}
		
		if (slot < 0 || slot >= BattleSide.MAX_SLOTS || !sourceSide.IsSlotEmpty(slot))
		{
			/*slot = -1;
			
			for (int i = 0; i < BattleSide.MAX_SLOTS; i++)
			{
				if (sourceSide.IsSlotEmpty(i))
				{
					slot = i;
					break;
				}
			}*/
			
			if (slot == -1)
			{
				battle.AppendBattleText("No slots available");
				return;
			}
		}
		
		int cost = familiar.energy;
		
		GD.Print($"SummonCommand: {familiar.GetPreferredName()} costs {cost} energy");
		
		if (projector.currentEnergy < cost)
		{
			//string fName = string.IsNullOrEmpty(familiar.nickname) ? (string.IsNullOrEmpty(familiar.data.name) ? "(no name)" : familiar.data.name) : familiar.nickname;
			string text = $"Not enough energy to summon {fName}";
			battle.AppendBattleText(text);
			return;
		}
		
		FamiliarActor actor = new(familiar);
		
		string pName = string.IsNullOrEmpty(projector.name) ? "(no name)" : projector.name;
		string aName = string.IsNullOrEmpty(actor.name) ? "(no name)" : actor.name;
		
		if (sourceSide.TrySummon(actor, slot))
		{
			projector.currentEnergy -= cost;
			GD.Print($"SummonCommand: {projector.name}'s Energy reduced by {cost} to {projector.currentEnergy}");
			
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(sourceSide);
			displays[slot].AssignFamiliar(actor);
			
			if (!battle.summonedFamiliars.Contains(familiar))
			{
				battle.summonedFamiliars.Add(familiar);
			}
			
			string text = $"[b]{pName}[/b] summons [b]{aName}[/b]";
			displays[slot].PlayAnimation("summon");
			battle.AppendBattleText(text);
			battle.RefreshAllDisplays();
		}
		else
		{
			battle.AppendBattleText("Failed to summon");
			GD.Print("SummonCommand: Failed to summon");
		}
		
		GD.Print($"Execute {GetType().Name} source=projector {(source as Projector).name}");
	}
}

public partial class DismissCommand : BattleCommand
{
	public override void Execute(BattleManager battle)
	{
		if (source is not Projector proj)
		{
			return;
		}
		
		if (target is not FamiliarActor actor)
		{
			return;
		}
		
		if (actor.side != sourceSide)
		{
			return;
		}
		
		int slot = actor.slot;
		int refund = actor.currentEnergy;
		
		proj.currentEnergy = Math.Min(proj.currentEnergy + refund, proj.maxEnergy);
		
		actor.side.ClearSlot(slot);
		
		battle.InvalidateFamiliarCommands(actor, this);
		
		FamiliarDisplay[] displays = battle.GetFamiliarDisplays(actor.side);
		
		if (slot >= 0 && slot < displays.Length)
		{
			displays[slot].PlayExit("dismiss");
		}
		
		string aName = string.IsNullOrEmpty(actor.name) ? "(No name)" : actor.name;
		string pName = string.IsNullOrEmpty(proj.name) ? "(No name)" : proj.name;
		
		battle.AppendBattleText($"[b]{pName}[/b] dismisses [b]{aName}[/b] and recovers [b]{refund}[/b] energy.");
		
		//battle.RefreshAllDisplays();
		
		GD.Print($"Execute {GetType().Name} source=projector {(source as Projector).name}");
	}
}

public partial class AttackCommand : BattleCommand
{
	public int power {get; set;} = 0;
	
	public bool isMagicAttack {get; set;} = false;
	public bool isMagicTarget {get; set;} = false;
	
	public override void Execute(BattleManager battle)
	{
		if (source is not FamiliarActor srcFam || !srcFam.isAlive)
		{
			isValid = false;
			return;
		}
		
		if (!IsUsableTarget(target))
		{
			target = null;
			Retarget(battle);
			
			if (!IsUsableTarget(target))
			{
				battle.AppendBattleText("No target available");
				return;
			}
		}
		
		int attackStat = GetAttackStat(srcFam);
		int defenseStat = GetDefenseStat(target);
		
		float defFactor = 1f;
		
		string fName = string.IsNullOrEmpty(srcFam.name) ? "(no name)" : srcFam.name;
		string fEnemyPrefix = sourceSide == battle.enemySide ? "Enemy " : "";
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		if (target is FamiliarActor tFam)
		{
			defFactor = tFam.defenseFactor;
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
		}
		else if (target is Projector tProj)
		{
			tName = string.IsNullOrEmpty(tProj.name) ? "(no name)" : tProj.name;
		}
		
		float raw = (float)(attackStat * power) / Mathf.Max(1, defenseStat);
		int damage = Mathf.Max(1, Mathf.RoundToInt(raw / defFactor));
		
		ApplyDamage(target, damage);
		
		string text = $"{fEnemyPrefix}[b]{fName}[/b] attacks and deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b]";
		battle.AppendBattleText(text);
		
		if (target is FamiliarActor fam2)
		{
			BattleSide enemySide = fam2.side;
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(enemySide);
			
			int slot = enemySide.GetSlotIndex(fam2);
			
			if (slot >= 0 && slot < BattleSide.MAX_SLOTS)
			{
				displays[slot].UpdateDisplay();
				displays[slot].PlayAnimation("damage");
			}
			
			if (!fam2.isAlive)
			{
				if (slot != -1)
				{
					enemySide.ClearSlot(slot);
					
					FamiliarDisplay[] famDisplays = enemySide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
					famDisplays[slot].PlayExit("eliminate");
					
					string fEnemyPrefix2 = enemySide == battle.enemySide ? "Enemy " : "";
					text = $"{fEnemyPrefix2}[b]{fam2.name}[/b] was eliminated";
					battle.AppendBattleText(text, false);
					
					if (!battle.isProjectorEncounter && fam2.side == battle.enemySide)
					{
						battle.defeatedFamiliars.Add(fam2.familiar);
					}
				}
			}
		}
		else if (target is Projector proj)
		{
			ProjectorDisplay display = sourceSide == battle.playerSide ? battle.projectorDisplayE : battle.projectorDisplayP;
			display.PlayAnimation("damage");
			display.UpdateDisplay();
			
			if (proj.currentEnergy <= 0)
			{
				text = $"[b]{proj.name}'s[/b] Energy was reduced to 0";
				battle.AppendBattleText(text, false);
			}
		}
		
		//battle.RefreshAllDisplays();
		
		GD.Print($"Execute {GetType().Name} source={(source as FamiliarActor)?.slot} {(source as FamiliarActor).name}");
	}
	
	public override void Retarget(BattleManager battle)
	{
		GD.Print("AttackCommand: Retargeting attack");
		
		BattleSide enemySide = sourceSide == battle.playerSide ? battle.enemySide : battle.playerSide;
		
		if (enemySide.CountActiveFamiliars() > 0)
		{
			Godot.Collections.Array<FamiliarActor> famList = enemySide.GetFamiliarList();
			
			foreach (var fam in famList)
			{
				GD.Print($"   {fam.name}");
			}
			
			int idx = (int)(GD.Randi() % famList.Count);
			
			target = famList[idx];
			
			GD.Print($"AttackCommand: new target {((FamiliarActor)target).name}");
		}
		else if (enemySide.projector != null && enemySide.projector.currentEnergy > 0)
		{
			target = enemySide.projector;
		}
		else
		{
			isValid = false;
		}
	}
	
	public bool IsUsableTarget(object target)
	{
		if (target is FamiliarActor fam)
		{
			return fam.isAlive && fam.side != null && fam.side.GetSlotIndex(fam) >= 0;
		}
		if (target is Projector proj)
		{
			return proj.currentEnergy > 0;
		}
		
		return false;
	}
	
	public int GetAttackStat(object source)
	{
		if (source is FamiliarActor fam)
		{
			return Mathf.Max(isMagicAttack ? fam.ModMAttack() : fam.ModPAttack(), 1);
		}
		
		int level = 1;
		
		if (source is Projector proj)
		{
			level = proj.level;
		}
		
		return Mathf.Max(level, 1);
	}
	
	public int GetDefenseStat(object target)
	{
		if (target is FamiliarActor fam)
		{
			return Mathf.Max(isMagicTarget ? fam.ModMDefense() : fam.ModPDefense(), 1);
		}
		
		int level = 1;
		
		if (target is Projector proj)
		{
			level = proj.level;
		}
		
		return Mathf.Max(level, 1);
	}
	
	public void ApplyDamage(object target, int amount)
	{
		if (target is IBattleActor actor)
		{
			actor.Damage(amount);
		}
		else if (target is Projector proj)
		{
			proj.Damage(amount);
		}
	}
}

public partial class DefendCommand : BattleCommand
{
	public DefendCommand()
	{
		speedFactor = 2f;
	}
	
	public override void Execute(BattleManager battle)
	{
		if (source is not FamiliarActor actor)
		{
			return;
		}
		
		string name = string.IsNullOrEmpty(actor.familiar?.GetPreferredName()) ? "No Name" : actor.familiar.GetPreferredName();
		string enemyPrefix = sourceSide == battle.enemySide ? "Enemy " : "";
		
		battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b] defends.");
		
		actor.defenseFactor = Math.Max(2, actor.defenseFactor);
		
		GD.Print($"Execute {GetType().Name} source={(source as FamiliarActor)?.slot} {(source as FamiliarActor).name}");
	}
}

public partial class FocusCommand : BattleCommand
{
	public override void Execute(BattleManager battle)
	{
		if (source is not Projector proj)
		{
			battle.AppendBattleText("Focus command failed: source not projector");
			return;
		}
		
		int amount = (int)(GD.Randi() % 10) + 1;
		
		battle.AppendBattleText($"[b]{proj.name}[/b] focuses and recovers [b]{amount}[/b] energy.");
		
		if (source is Projector projector)
		{
			projector.currentEnergy = Mathf.Min(projector.maxEnergy, projector.currentEnergy + amount);
		}
		
		ProjectorDisplay display = sourceSide == battle.playerSide ? battle.projectorDisplayP : battle.projectorDisplayE;
		
		display.PlayAnimation("focus");
		display.UpdateDisplay();
		
		//battle.RefreshAllDisplays();
		
		GD.Print($"Execute {GetType().Name} source=projector {(source as Projector).name}");
	}
}

public partial class SkillCommand : BattleCommand
{
	public RSkillData skill {get; set;}
	
	public TargetPattern targetPattern {get; set;}
	
	public int cost {get; set;} = 0;
	
	public int power {get; set;} = 0;
	public float splash {get; set;} = 0f;
	public bool overwhelming {get; set;} = false;
	public float drain {get; set;} = 0f;
	
	public int heal {get; set;} = 0;
	
	public float defenseSelf {get; set;} = 1f;
	public float defenseTarget {get; set;} = 1f;
	
	public bool isMagicAttack {get; set;} = false;
	public bool isMagicTarget {get; set;} = false;
	
	public StatEffect statEffect {get; set;} = StatEffect.None;
	public int statMod {get; set;} = 0;
	public int pAttackMod {get; set;} = 0;
	public int mAttackMod {get; set;} = 0;
	public int pDefenseMod {get; set;} = 0;
	public int mDefenseMod {get; set;} = 0;
	public int speedMod {get; set;} = 0;
	public float modChance {get; set;} = 0f;
	
	public override void Execute(BattleManager battle)
	{
		if (source is not FamiliarActor srcFam || !srcFam.isAlive)
		{
			isValid = false;
			return;
		}
		
		if (!OpenTarget() && !IsUsableTarget(target))
		{
			target = null;
			Retarget(battle);
			
			if (!IsUsableTarget(target))
			{
				battle.AppendBattleText("No target available");
				return;
			}
		}
		
		battle.AppendBattleText($"[b]{srcFam.name}[/b] uses [b]{skill.name}[/b]...");
		
		if (cost > 0 && srcFam.currentEnergy <= cost)
		{
			battle.AppendBattleText($"{srcFam.name} doesn't have enough energy.", false);
			return;
		}
		
		srcFam.currentEnergy -= cost;
		
		if (targetPattern == TargetPattern.Self)
		{
			if (heal > 0)
			{
				HealTarget(srcFam, srcFam, battle);
			}
			
			if (defenseSelf != 1f)
			{
				DefendTarget(srcFam, defenseSelf, battle);
			}
			
			//if (statEffect != StatEffect.None && statMod != 0 && modChance > 0f)
			if (HasStatMods() && modChance > 0f)
			{
				ModifyTarget(srcFam, statEffect, statMod, modChance, battle);
			}
		}
		else if (SingleTarget())
		{
			if (power > 0)
			{
				AttackTarget(srcFam, target, battle);
			}
			
			if (heal > 0)
			{
				HealTarget(srcFam, target, battle);
			}
			
			if (defenseSelf != 1f)
			{
				DefendTarget(srcFam, defenseSelf, battle);
			}
			
			if (defenseTarget != 1f)
			{
				DefendTarget(target, defenseTarget, battle);
			}
			
			//if (statEffect != StatEffect.None && statMod != 0 && modChance > 0f)
			if (HasStatMods() && modChance > 0f)
			{
				ModifyTarget(target, statEffect, statMod, modChance, battle);
			}
		}
		else if (MultiTarget())
		{
			Godot.Collections.Array<RefCounted> targets = new();
			
			if (targetPattern == TargetPattern.AllAllies || targetPattern == TargetPattern.AllUnits)
			{
				foreach (var fam in sourceSide.GetFamiliarList())
				{
					targets.Add(fam);
				}
			}
			
			if (targetPattern == TargetPattern.AllEnemies || targetPattern == TargetPattern.AllUnits)
			{
				BattleSide enemySide = sourceSide == battle.playerSide ? battle.enemySide : battle.playerSide;
				
				foreach (var fam in enemySide.GetFamiliarList())
				{
					targets.Add(fam);
				}
				
				if (enemySide.CountActiveFamiliars() == 0 && enemySide.projector != null && enemySide.projector.currentEnergy > 0)
				{
					targets.Add(enemySide.projector);
				}
			}
			
			if (power > 0)
			{
				foreach (var t in targets)
				{
					AttackTarget(srcFam, t, battle);
				}
			}
			
			if (heal > 0)
			{
				foreach (var t in targets)
				{
					HealTarget(srcFam, t, battle);
				}
			}
			
			if (defenseSelf != 1f || defenseTarget != 1f)
			{
				foreach (var t in targets)
				{
					if (ReferenceEquals(t, srcFam))
					{
						DefendTarget(t, defenseSelf, battle);
					}
					else
					{
						DefendTarget(t, defenseTarget, battle);
					}
				}
			}
			
			//if (statEffect != StatEffect.None && statMod != 0 && modChance > 0f)
			if (HasStatMods() && modChance > 0f)
			{
				foreach (var t in targets)
				{
					ModifyTarget(t, statEffect, statMod, modChance, battle);
				}
			}
		}
		
		if (!srcFam.isAlive)
		{
			int slot = sourceSide.GetSlotIndex(srcFam);
			
			if (slot >= 0)
			{
				sourceSide.ClearSlot(slot);
				battle.InvalidateFamiliarCommands(srcFam, this);
				
				FamiliarDisplay[] displays = sourceSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
				
				if (slot < displays.Length)
				{
					displays[slot].PlayExit("eliminate");
				}
			}
			
			string fEnemyPrefix = sourceSide == battle.enemySide ? "Enemy " : "";
			string text = $"{fEnemyPrefix}[b]{srcFam.name}[/b] eliminated itself from exhaustion";
			battle.AppendBattleText(text, false);
			
			if (!battle.isProjectorEncounter && srcFam.side == battle.enemySide)
			{
				battle.defeatedFamiliars.Add(srcFam.familiar);
			}
		}
		
		//battle.RefreshAllDisplays();
		
		GD.Print($"Execute {GetType().Name} source={(source as FamiliarActor)?.slot} {(source as FamiliarActor).name}");
	}
	
	public override void Retarget(BattleManager battle)
	{
		if (OpenTarget())
		{
			return;
		}
		
		if (targetPattern == TargetPattern.OneAlly)
		{
			if (sourceSide.CountActiveFamiliars() > 0)
			{
				Godot.Collections.Array<FamiliarActor> famList = sourceSide.GetFamiliarList();
				
				int idx = (int)(GD.Randi() % famList.Count);
				
				target = famList[idx];
			}
			else
			{
				isValid = false;
			}
		}
		else if (targetPattern == TargetPattern.OneEnemy)
		{
			BattleSide enemySide = sourceSide == battle.playerSide ? battle.enemySide : battle.playerSide;
			
			if (enemySide.CountActiveFamiliars() > 0)
			{
				Godot.Collections.Array<FamiliarActor> famList = enemySide.GetFamiliarList();
				
				int idx = (int)(GD.Randi() % famList.Count);
				
				target = famList[idx];
			}
			else if (enemySide.projector != null && enemySide.projector.currentEnergy > 0)
			{
				target = enemySide.projector;
			}
			else
			{
				isValid = false;
			}
		}
	}
	
	public bool IsUsableTarget(object target)
	{
		if (target is FamiliarActor fam)
		{
			return fam.isAlive && fam.side != null && fam.side.GetSlotIndex(fam) >= 0;
		}
		if (target is Projector proj)
		{
			return proj.currentEnergy > 0;
		}
		
		return false;
	}
	
	public int GetAttackStat(object source)
	{
		if (source is FamiliarActor fam)
		{
			return isMagicAttack ? fam.ModMAttack() : fam.ModPAttack();
		}
		
		return 10;
	}
	
	public int GetDefenseStat(object target)
	{
		if (target is FamiliarActor fam)
		{
			return isMagicTarget ? fam.ModMDefense() : fam.ModPDefense();
		}
		
		int level = 1;
		
		if (target is Projector proj)
		{
			level = proj.level;
		}
		
		return Mathf.Max(level, 1);
	}
	
	public void HealTarget(FamiliarActor srcFam, object target, BattleManager battle)
	{
		int healStat = GetAttackStat(srcFam);
		
		string fName = string.IsNullOrEmpty(srcFam.name) ? "(no name)" : srcFam.name;
		string fEnemyPrefix = sourceSide == battle.enemySide? "Enemy " : "";
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		float healMult = 1f;
		
		if (target is FamiliarActor tFam)
		{
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
			
			if (skill.type != null)
			{
				foreach (var tgtType in tFam.familiar.types)
				{
					healMult *= skill.type.HealMultiplier(tgtType);
				}
			}
		}
		else if (target is Projector tProj)
		{
			tName = string.IsNullOrEmpty(tProj.name) ? "(no name)" : tProj.name;
		}
		
		int healing = (int)(healStat * heal * healMult);
		
		ApplyHealing(target, healing);
		
		if (healMult != 1f)
		{
			string potentText;
			
			if (healMult < 0.6f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily discordant[/b].";
			}
			else if (healMult < 0.8f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]discordant[/b].";
			}
			else if (healMult < 1f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat discordant[/b].";
			}
			else if (healMult <= 1.3f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat resonant[/b].";
			}
			else if (healMult < 1.6f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]resonant[/b].";
			}
			else
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily resonant[/b].";
			}
			
			battle.AppendBattleText(potentText, false);
		}
		
		string text = $"{fEnemyPrefix}[b]{fName}[/b] heals {healing} energy for {tEnemyPrefix}[b]{tName}[/b]";
		battle.AppendBattleText(text, false);
		
		if (target is FamiliarActor fam2)
		{
			BattleSide targetSide = fam2.side;
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(targetSide);
			
			int slot = targetSide.GetSlotIndex(fam2);
			
			if (slot >= 0 && slot < BattleSide.MAX_SLOTS)
			{
				displays[slot].UpdateDisplay();
				displays[slot].PlayAnimation("heal");
			}
			
			if (SingleTarget() && splash > 0f)
			{
				FamiliarActor famLeft = targetSide.GetLeftFamiliar(slot);
				
				if (famLeft != null)
				{
					healMult = 1f;
					
					if (skill.type != null)
					{
						foreach (var tgtType in famLeft.familiar.types)
						{
							healMult *= skill.type.HealMultiplier(tgtType);
						}
					}
					
					healing = (int)(healStat * heal * healMult * splash);
					
					ApplyHealing(famLeft, healing);
					
					tName = string.IsNullOrEmpty(famLeft.name) ? "(no name)" : famLeft.name;
					
					if (healMult != 1f)
					{
						string potentText;
						
						if (healMult < 0.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily discordant[/b].";
						}
						else if (healMult < 0.8f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]discordant[/b].";
						}
						else if (healMult < 1f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat discordant[/b].";
						}
						else if (healMult <= 1.3f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat resonant[/b].";
						}
						else if (healMult < 1.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]resonant[/b].";
						}
						else
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily resonant[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Healing's splash heals {healing} energy for [b]{tName}[/b]";
					battle.AppendBattleText(text, false);
					
					int slotL = slot - 1;
					
					if (slotL >= 0 && slotL < BattleSide.MAX_SLOTS)
					{
						displays[slotL].UpdateDisplay();
						displays[slotL].PlayAnimation("heal");
					}
				}
				
				FamiliarActor famRight = targetSide.GetRightFamiliar(slot);
				
				if (famRight != null)
				{
					healMult = 1f;
					
					if (skill.type != null)
					{
						foreach (var tgtType in famRight.familiar.types)
						{
							healMult *= skill.type.HealMultiplier(tgtType);
						}
					}
					
					healing = (int)(healStat * heal * healMult * splash);
					
					ApplyHealing(famRight, healing);
					
					tName = string.IsNullOrEmpty(famRight.name) ? "(no name)" : famRight.name;
					
					if (healMult != 1f)
					{
						string potentText;
						
						if (healMult < 0.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily discordant[/b].";
						}
						else if (healMult < 0.8f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]discordant[/b].";
						}
						else if (healMult < 1f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat discordant[/b].";
						}
						else if (healMult <= 1.3f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat resonant[/b].";
						}
						else if (healMult < 1.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]resonant[/b].";
						}
						else
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily resonant[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Healing's splash heals {healing} energy for [b]{tName}[/b]";
					battle.AppendBattleText(text, false);
					
					int slotR = slot + 1;
					
					if (slotR >= 0 && slotR < BattleSide.MAX_SLOTS)
					{
						displays[slotR].UpdateDisplay();
						displays[slotR].PlayAnimation("heal");
					}
				}
			}
		}
	}
	
	public void AttackTarget(FamiliarActor srcFam, object target, BattleManager battle)
	{
		int attackStat = GetAttackStat(srcFam);
		int defenseStat = GetDefenseStat(target);
		
		float defFactor = 1f;
		
		string fName = string.IsNullOrEmpty(srcFam.name) ? "(no name)" : srcFam.name;
		string fEnemyPrefix = sourceSide == battle.enemySide ? "Enemy " : "";
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		float dmgMult = 1f;
		
		if (target is FamiliarActor tFam)
		{
			defFactor = tFam.defenseFactor;
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
			
			if (skill.type != null)
			{
				foreach (var tgtType in tFam.familiar.types)
				{
					dmgMult *= skill.type.DamageMultiplier(tgtType);
				}
			}
		}
		else if (target is Projector tProj)
		{
			tName = string.IsNullOrEmpty(tProj.name) ? "(no name)" : tProj.name;
		}
		
		float raw = (float)(attackStat * power) / Mathf.Max(defenseStat, 1);
		int damage = dmgMult == 0f ? 0 : Mathf.Max(1, Mathf.RoundToInt((raw / defFactor) * dmgMult));
		
		int energyBefore = 0;
		
		if (target is FamiliarActor famBefore)
		{
			energyBefore = famBefore.currentEnergy;
		}
		else if (target is Projector projBefore)
		{
			energyBefore = projBefore.currentEnergy;
		}
		
		ApplyDamage(target, damage, overwhelming, battle);
		
		if (dmgMult != 1f)
		{
			string potentText;
			
			if (dmgMult == 0f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]immune[/b].";
			}
			else if (dmgMult < 0.6f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily resistant[/b].";
			}
			else if (dmgMult < 0.8f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]resistant[/b].";
			}
			else if (dmgMult < 1f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat resistant[/b].";
			}
			else if (dmgMult <= 1.3f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat vulnerable[/b].";
			}
			else if (dmgMult < 1.6f)
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]vulnerable[/b].";
			}
			else
			{
				potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily vulnerable[/b].";
			}
			
			battle.AppendBattleText(potentText, false);
		}
		
		string text = $"{fEnemyPrefix}[b]{fName}[/b] deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
		battle.AppendBattleText(text, false);
		
		if (drain > 0f)
		{
			int actual = Mathf.Min(damage, energyBefore);
			int drainHeal = Mathf.RoundToInt(actual * drain);
			
			if (drainHeal > 0)
			{
				ApplyHealing(source, drainHeal);
				
				text = $"{fEnemyPrefix}[b]{fName}[/b] drains {drainHeal} energy from {tEnemyPrefix}[b]{tName}[/b].";
				battle.AppendBattleText(text, false);
			}
		}
		
		if (target is FamiliarActor fam2)
		{
			BattleSide targetSide = fam2.side;
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(targetSide);
			
			int slot = targetSide.GetSlotIndex(fam2);
			
			if (slot >= 0 && slot < BattleSide.MAX_SLOTS)
			{
				displays[slot].UpdateDisplay();
				displays[slot].PlayAnimation("damage");
			}
			
			if (!fam2.isAlive)
			{
				if (slot != -1)
				{
					targetSide.ClearSlot(slot);
					battle.InvalidateFamiliarCommands(fam2, this);
					
					FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
					famDisplays[slot].PlayExit("eliminate");
					
					string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
					text = $"{fEnemyPrefix2}[b]{fam2.name}[/b] was eliminated";
					battle.AppendBattleText(text, false);
					
					if (!battle.isProjectorEncounter && fam2.side == battle.enemySide)
					{
						battle.defeatedFamiliars.Add(fam2.familiar);
					}
				}
			}
			
			if (SingleTarget() && splash > 0f)
			{
				FamiliarActor famLeft = fam2.side.GetLeftFamiliar(slot);
				
				if (famLeft != null)
				{
					int defenseStatLeft = GetDefenseStat(famLeft);
					defFactor = famLeft.defenseFactor;
					
					dmgMult = 1f;
					
					if (skill.type != null)
					{
						foreach (var tgtType in famLeft.familiar.types)
						{
							dmgMult *= skill.type.DamageMultiplier(tgtType);
						}
					}
					
					raw = (float)(attackStat * power * splash) / Mathf.Max(defenseStatLeft, 1);
					damage = dmgMult == 0f ? 0 : Mathf.Max(1, Mathf.RoundToInt((raw / defFactor) * dmgMult));
					
					energyBefore = famLeft.currentEnergy;
					
					ApplyDamage(famLeft, damage, false, battle);
					
					tName = string.IsNullOrEmpty(famLeft.name) ? "(no name)" : famLeft.name;
					
					if (dmgMult != 1f)
					{
						string potentText;
						
						if (dmgMult == 0f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]immune[/b].";
						}
						else if (dmgMult < 0.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily resistant[/b].";
						}
						else if (dmgMult < 0.8f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]resistant[/b].";
						}
						else if (dmgMult < 1f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat resistant[/b].";
						}
						else if (dmgMult <= 1.3f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat vulnerable[/b].";
						}
						else if (dmgMult < 1.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]vulnerable[/b].";
						}
						else
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily vulnerable[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Attack's splash deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
					battle.AppendBattleText(text, false);
					
					if (drain > 0f)
					{
						int actual = Mathf.Min(damage, energyBefore);
						int drainHeal = Mathf.RoundToInt(actual * drain);
						
						if (drainHeal > 0)
						{
							ApplyHealing(source, drainHeal);
							
							text = $"{fEnemyPrefix}[b]{fName}[/b] drains {drainHeal} energy from {tEnemyPrefix}[b]{tName}[/b].";
							battle.AppendBattleText(text, false);
						}
					}
					
					int slotL = slot - 1;
					
					if (slotL >= 0 && slotL < BattleSide.MAX_SLOTS)
					{
						displays[slotL].UpdateDisplay();
						displays[slotL].PlayAnimation("damage");
					}
					
					if (!famLeft.isAlive)
					{
						if (slotL != -1)
						{
							targetSide.ClearSlot(slotL);
							battle.InvalidateFamiliarCommands(famLeft, this);
							
							FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
							famDisplays[slotL].PlayExit("eliminate");
							
							string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
							text = $"{fEnemyPrefix2}[b]{famLeft.name}[/b] was eliminated";
							battle.AppendBattleText(text, false);
							
							if (!battle.isProjectorEncounter && famLeft.side == battle.enemySide)
							{
								battle.defeatedFamiliars.Add(famLeft.familiar);
							}
						}
					}
				}
				
				FamiliarActor famRight = fam2.side.GetRightFamiliar(slot);
				
				if (famRight != null)
				{
					int defenseStatRight = GetDefenseStat(famRight);
					defFactor = famRight.defenseFactor;
					
					dmgMult = 1f;
					
					if (skill.type != null)
					{
						foreach (var tgtType in famRight.familiar.types)
						{
							dmgMult *= skill.type.DamageMultiplier(tgtType);
						}
					}
					
					raw = (float)(attackStat * power * splash) / Mathf.Max(defenseStatRight, 1);
					damage = dmgMult == 0f ? 0 : Mathf.Max(1, Mathf.RoundToInt((raw / defFactor) * dmgMult));
					
					energyBefore = famRight.currentEnergy;
					
					ApplyDamage(famRight, damage, false, battle);
					
					tName = string.IsNullOrEmpty(famRight.name) ? "(no name)" : famRight.name;
					
					if (dmgMult != 1f)
					{
						string potentText;
						
						if (dmgMult == 0f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]immune[/b].";
						}
						else if (dmgMult < 0.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily resistant[/b].";
						}
						else if (dmgMult < 0.8f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]resistant[/b].";
						}
						else if (dmgMult < 1f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat resistant[/b].";
						}
						else if (dmgMult <= 1.3f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]somewhat vulnerable[/b].";
						}
						else if (dmgMult < 1.6f)
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]vulnerable[/b].";
						}
						else
						{
							potentText = $"{fEnemyPrefix}[b]{fName}[/b] was [b]heavily vulnerable[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Attack's splash deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
					battle.AppendBattleText(text, false);
					
					if (drain > 0f)
					{
						int actual = Mathf.Min(damage, energyBefore);
						int drainHeal = Mathf.RoundToInt(actual * drain);
						
						if (drainHeal > 0)
						{
							ApplyHealing(source, drainHeal);
							
							text = $"{fEnemyPrefix}[b]{fName}[/b] drains {drainHeal} energy from {tEnemyPrefix}[b]{tName}[/b].";
							battle.AppendBattleText(text, false);
						}
					}
					
					int slotR = slot + 1;
					
					if (slotR >= 0 && slotR < BattleSide.MAX_SLOTS)
					{
						displays[slotR].UpdateDisplay();
						displays[slotR].PlayAnimation("damage");
					}
					
					if (!famRight.isAlive)
					{
						if (slotR != -1)
						{
							targetSide.ClearSlot(slotR);
							battle.InvalidateFamiliarCommands(famRight, this);
							
							FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
							famDisplays[slotR].PlayExit("eliminate");
							
							string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
							text = $"{fEnemyPrefix2}[b]{famRight.name}[/b] was eliminated";
							battle.AppendBattleText(text, false);
							
							if (!battle.isProjectorEncounter && famRight.side == battle.enemySide)
							{
								battle.defeatedFamiliars.Add(famRight.familiar);
							}
						}
					}
				}
			}
		}
		else if (target is Projector proj)
		{
			ProjectorDisplay display = sourceSide == battle.playerSide ? battle.projectorDisplayE : battle.projectorDisplayP;
			display.PlayAnimation("damage");
			display.UpdateDisplay();
			
			if (proj.currentEnergy <= 0)
			{
				text = $"[b]{proj.name}'s[/b] Energy was reduced to 0";
				battle.AppendBattleText(text, false);
			}
		}
	}
	
	public void DefendTarget(object target, float defFactor, BattleManager battle)
	{
		if (defFactor <= 0)
		{
			GD.Print($"BattleCommand: invalid defense factor ({defFactor})");
			battle.AppendBattleText($"Skill Error: invalid defense factor ({defFactor})", false);
			return;
		}
		
		if (target is Projector proj)
		{
			//GD.Print($"BattleCommand: invalid defense target ({proj.name})");
			//battle.AppendBattleText($"Skill Error: invalid defense target ({proj.name})", false);
			return;
		}
		
		string fName = "(no name)";
		string fEnemyPrefix = "";
		
		if (source is FamiliarActor fam)
		{
			fName = string.IsNullOrEmpty(fam.name) ? "(no name)" : fam.name;
			fEnemyPrefix = sourceSide == battle.enemySide? "Enemy " : "";
		}
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		if (target is FamiliarActor tFam)
		{
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
			
			if (defFactor > 1f)
			{
				tFam.defenseFactor = Mathf.Max(defFactor, tFam.defenseFactor);
			}
			else if (defFactor < 1f && defFactor > 0f)
			{
				tFam.defenseFactor = Mathf.Min(defFactor, tFam.defenseFactor);
			}
		}
		
		string defDescription = "";
		
		if (defFactor >= 2.25f)
		{
			defDescription = "greatly defended";
		}
		else if (defFactor >= 1.75f && defFactor < 2.25f)
		{
			defDescription = "defended";
		}
		else if (defFactor > 1f && defFactor < 1.75f)
		{
			defDescription = "moderately defended";
		}
		else if (defFactor >= 0.5f && defFactor < 1f)
		{
			defDescription = "vulnerable";
		}
		else if (defFactor > 0f && defFactor < 0.5f)
		{
			defDescription = "greatly vulnerable";
		}
		
		if (defFactor != 1f)
		{
			string tText = ReferenceEquals(target, source) ? "itself" : $"{tEnemyPrefix}[b]{tName}[/b]";
			string text = $"{fEnemyPrefix}[b]{fName}[/b] makes {tText} {defDescription}.";
			battle.AppendBattleText(text, false);
		}
	}
	
	public void ModifyTarget(object target, StatEffect effect, int bonus, float chance, BattleManager battle)
	{
		if (target is not FamiliarActor fam)
		{
			return;
		}
		
		if (!fam.isAlive)
		{
			return;
		}
		
		string enemyPrefix = fam.side == battle.enemySide ? "Enemy " : "";
		string name = string.IsNullOrEmpty(fam.name) ? "(no name)" : fam.name;
		//string dir = bonus > 0 ? "raised" : "lowered";
		
		if (chance < 1f && GD.Randf() > chance)
		{
			battle.AppendBattleText($"Skill failed to modify {enemyPrefix}[b]{name}[/b]'s stats.", false);
			return;
		}
		
		//if (effect == StatEffect.PAttack || effect == StatEffect.AllAttack || effect == StatEffect.AllPhysical || effect == StatEffect.AllStats)
		if (pAttackMod != 0) 
		{
			int original = fam.pAttackBonus;
			fam.pAttackBonus = Mathf.Clamp(fam.pAttackBonus + pAttackMod, -5, 5);
			string dir = pAttackMod > 0 ? "raised" : "lowered";
			
			if (original != fam.pAttackBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical attack {dir} by {Mathf.Abs(fam.pAttackBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical attack was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.MAttack || effect == StatEffect.AllAttack || effect == StatEffect.AllMagical || effect == StatEffect.AllStats)
		if (mAttackMod != 0)
		{
			int original = fam.mAttackBonus;
			fam.mAttackBonus = Mathf.Clamp(fam.mAttackBonus + mAttackMod, -5, 5);
			string dir = mAttackMod > 0 ? "raised" : "lowered";
			
			if (original != fam.mAttackBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical attack {dir} by {Mathf.Abs(fam.mAttackBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical attack was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.PDefense || effect == StatEffect.AllDefense || effect == StatEffect.AllPhysical || effect == StatEffect.AllStats)
		if (pDefenseMod != 0)
		{
			int original = fam.pDefenseBonus;
			fam.pDefenseBonus = Mathf.Clamp(fam.pDefenseBonus + pDefenseMod, -5, 5);
			string dir = pDefenseMod > 0 ? "raised" : "lowered";
			
			if (original != fam.pDefenseBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical defense {dir} by {Mathf.Abs(fam.pDefenseBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical defense was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.MDefense || effect == StatEffect.AllDefense || effect == StatEffect.AllMagical || effect == StatEffect.AllStats)
		if (mDefenseMod != 0)
		{
			int original = fam.mDefenseBonus;
			fam.mDefenseBonus = Mathf.Clamp(fam.mDefenseBonus + mDefenseMod, -5, 5);
			string dir = mDefenseMod > 0 ? "raised" : "lowered";
			
			if (original != fam.mDefenseBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical defense {dir} by {Mathf.Abs(fam.mDefenseBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical defense was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.Speed || effect == StatEffect.AllStats)
		if (speedMod != 0)
		{
			int original = fam.speedBonus;
			fam.speedBonus = Mathf.Clamp(fam.speedBonus + speedMod, -5, 5);
			string dir = speedMod > 0 ? "raised" : "lowered";
			
			if (original != fam.speedBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s speed {dir} by {Mathf.Abs(fam.speedBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s speed was unchanged.", false);
			}
		}
	}
	
	public void ApplyHealing(object target, int amount)
	{
		if (amount <= 0)
		{
			return;
		}
		
		if (target is not FamiliarActor fam)
		{
			return;
		}
		
		fam.Heal(amount);
	}
	
	public void ApplyDamage(object target, int amount, bool ow, BattleManager battle)
	{
		if (amount <= 0)
		{
			return;
		}
		
		if (target is FamiliarActor fam)
		{
			int before = fam.currentEnergy;
			
			fam.Damage(amount);
			
			if (ow && fam.currentEnergy <= 0 && fam.side?.projector != null)
			{
				int overflow = amount - before;
				
				if (overflow > 0)
				{
					fam.side.projector.Damage(overflow);
					ProjectorDisplay projDisplay = fam.side == battle.playerSide ? battle.projectorDisplayP : battle.projectorDisplayE;
					projDisplay.PlayAnimation("damage");
					Projector proj = fam.side.projector;
					string pName = string.IsNullOrEmpty(proj.name) ? "(no name)" : proj.name;
					battle.AppendBattleText($"Overflow damaged [b]{pName}[/b] for {overflow}.", false);
				}
			}
		}
		else if (target is Projector proj)
		{
			proj.Damage(amount);
		}
	}
	
	public void AssignSkill(RSkillData skl)
	{
		skill = skl;
		
		targetPattern = skill.targetPattern;
		
		cost = skill.cost;
		
		speedFactor = skill.speedFactor;
		
		isMagicAttack = skill.isMagicalAttack;
		isMagicTarget = skill.isMagicalDefense;
		
		power = skill.power;
		splash = skill.splashFactor;
		overwhelming = skill.overwhelming;
		drain = skill.drain;
		
		heal = skill.healPower;
		
		defenseSelf = skill.defenseFactorOnUser;
		defenseTarget = skill.defenseFactorOnTarget;
		
		statEffect = skill.statEffect;
		statMod = skill.statMod;
		pAttackMod = skill.pAttackMod;
		mAttackMod = skill.mAttackMod;
		pDefenseMod = skill.pDefenseMod;
		mDefenseMod = skill.mDefenseMod;
		speedMod = skill.speedMod;
		modChance = skill.modChance;
	}
	
	public bool SingleTarget()
	{
		return targetPattern == TargetPattern.OneAlly || targetPattern == TargetPattern.OneEnemy;
	}
	
	public bool MultiTarget()
	{
		return targetPattern == TargetPattern.AllAllies || targetPattern == TargetPattern.AllEnemies || targetPattern == TargetPattern.AllUnits;
	}
	
	public bool OpenTarget()
	{
		return targetPattern != TargetPattern.OneAlly && targetPattern != TargetPattern.OneEnemy;
	}
	
	public bool HasStatMods() => pAttackMod != 0 || mAttackMod != 0 || pDefenseMod != 0 || mDefenseMod != 0 || speedMod != 0;
}

public partial class SpellCommand : BattleCommand
{
	public RSpellData spell {get; set;}
	
	public TargetPattern spellPattern {get; set;}
	
	public int cost {get; set;} = 0;
	
	public int power {get; set;} = 0;
	public float splash {get; set;} = 0f;
	public float drain {get; set;} = 0f;
	
	public int heal {get; set;} = 0;
	
	public float defenseTarget {get; set;} = 1f;
	
	public bool isMagicTarget {get; set;} = false;
	
	public StatEffect statEffect {get; set;} = StatEffect.None;
	public int statMod {get; set;} = 0;
	public int pAttackMod {get; set;} = 0;
	public int mAttackMod {get; set;} = 0;
	public int pDefenseMod {get; set;} = 0;
	public int mDefenseMod {get; set;} = 0;
	public int speedMod {get; set;} = 0;
	public float modChance {get; set;} = 0f;
	
	public override void Execute(BattleManager battle)
	{
		if (source is not Projector proj || proj.currentEnergy == 0)
		{
			isValid = false;
			return;
		}
		
		if (!OpenTarget() && !IsUsableTarget(target))
		{
			target = null;
			Retarget(battle);
			
			if (!IsUsableTarget(target))
			{
				battle.AppendBattleText("No target available");
				return;
			}
		}
		
		battle.AppendBattleText($"[b]{proj.name}[/b] uses [b]{spell.name}[/b]...");
		
		if (cost > 0 && proj.currentEnergy < cost)
		{
			battle.AppendBattleText($"[b]{proj.name}[/b] doesn't have enough energy.", false);
			return;
		}
		
		proj.currentEnergy -= cost;
		
		if (SingleTarget())
		{
			if (power > 0)
			{
				AttackTarget(proj, target, battle);
			}
			
			if (heal > 0)
			{
				HealTarget(proj, target, battle);
			}
			
			if (defenseTarget != 1f)
			{
				DefendTarget(target, defenseTarget, battle);
			}
			
			//if (statEffect != StatEffect.None && statMod != 0 && modChance > 0f)
			if (HasStatMods() && modChance > 0f)
			{
				ModifyTarget(target, statEffect, statMod, modChance, battle);
			}
		}
		else if (MultiTarget())
		{
			Godot.Collections.Array<RefCounted> targets = new();
			
			if (spellPattern == TargetPattern.AllAllies || spellPattern == TargetPattern.AllUnits)
			{
				foreach (var fam in sourceSide.GetFamiliarList())
				{
					targets.Add(fam);
				}
			}
			
			if (spellPattern == TargetPattern.AllEnemies || spellPattern == TargetPattern.AllUnits)
			{
				BattleSide enemySide = sourceSide == battle.playerSide ? battle.enemySide : battle.playerSide;
				
				foreach (var fam in enemySide.GetFamiliarList())
				{
					targets.Add(fam);
				}
				
				if (enemySide.CountActiveFamiliars() == 0 && enemySide.projector != null && enemySide.projector.currentEnergy > 0)
				{
					targets.Add(enemySide.projector);
				}
			}
			
			if (power > 0)
			{
				foreach (var t in targets)
				{
					AttackTarget(proj, t, battle);
				}
			}
			
			if (heal > 0)
			{
				foreach (var t in targets)
				{
					HealTarget(proj, t, battle);
				}
			}
			
			if (defenseTarget != 1f)
			{
				foreach (var t in targets)
				{
					DefendTarget(t, defenseTarget, battle);
				}
			}
			
			//if (statEffect != StatEffect.None && statMod != 0 && modChance > 0f)
			if (HasStatMods() && modChance > 0f)
			{
				foreach (var t in targets)
				{
					ModifyTarget(t, statEffect, statMod, modChance, battle);
				}
			}
		}
		
		battle.RefreshAllDisplays();
		
		GD.Print($"Execute {GetType().Name} source={(source as Projector).name}");
	}
	
	public override void Retarget(BattleManager battle)
	{
		if (OpenTarget())
		{
			return;
		}
		
		if (spellPattern == TargetPattern.OneAlly)
		{
			if (sourceSide.CountActiveFamiliars() > 0)
			{
				Godot.Collections.Array<FamiliarActor> famList = sourceSide.GetFamiliarList();
				
				int idx = (int)(GD.Randi() % famList.Count);
				
				target = famList[idx];
			}
			else
			{
				isValid = false;
			}
		}
		else if (spellPattern == TargetPattern.OneEnemy)
		{
			BattleSide enemySide = sourceSide == battle.playerSide ? battle.enemySide : battle.playerSide;
			
			if (enemySide.CountActiveFamiliars() > 0)
			{
				Godot.Collections.Array<FamiliarActor> famList = enemySide.GetFamiliarList();
				
				int idx = (int)(GD.Randi() % famList.Count);
				
				target = famList[idx];
			}
			else if (enemySide.projector != null && enemySide.projector.currentEnergy > 0)
			{
				target = enemySide.projector;
			}
			else
			{
				isValid = false;
			}
		}
	}
	
	public bool IsUsableTarget(object target)
	{
		if (target is FamiliarActor fam)
		{
			return fam.isAlive && fam.side != null && fam.side.GetSlotIndex(fam) >= 0;
		}
		if (target is Projector proj)
		{
			return proj.currentEnergy > 0;
		}
		
		return false;
	}
	
	public int GetDefenseStat(object target)
	{
		if (target is FamiliarActor fam)
		{
			return isMagicTarget ? fam.ModMDefense() : fam.ModPDefense();
		}
		
		int level = 1;
		
		if (target is Projector proj)
		{
			level = proj.level;
		}
		
		return Mathf.Max(level, 1);
	}
	
	public void HealTarget(Projector proj, object target, BattleManager battle)
	{
		string pName = string.IsNullOrEmpty(proj.name) ? "(no name)" : proj.name;
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		float healMult = 1f;
		
		if (target is FamiliarActor tFam)
		{
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
			
			if (spell.type != null)
			{
				foreach (var tgtType in tFam.familiar.types)
				{
					healMult *= spell.type.HealMultiplier(tgtType);
				}
			}
		}
		else if (target is Projector tProj)
		{
			tName = string.IsNullOrEmpty(tProj.name) ? "(no name)" : tProj.name;
		}
		
		int healing = (int)(heal * healMult);
		
		ApplyHealing(target, healing);
		
		if (healMult != 1f)
		{
			string potentText;
			
			if (healMult < 0.6f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily discordant[/b].";
			}
			else if (healMult < 0.8f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]discordant[/b].";
			}
			else if (healMult < 1f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat discordant[/b].";
			}
			else if (healMult <= 1.3f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat resonant[/b].";
			}
			else if (healMult < 1.6f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]resonant[/b].";
			}
			else
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily resonant[/b].";
			}
			
			battle.AppendBattleText(potentText, false);
		}
		
		string text = $"[b]{pName}[/b] heals {healing} energy for {tEnemyPrefix}[b]{tName}[/b]";
		battle.AppendBattleText(text, false);
		
		if (target is FamiliarActor fam2)
		{
			BattleSide targetSide = fam2.side;
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(targetSide);
			
			int slot = targetSide.GetSlotIndex(fam2);
			
			if (slot >= 0 && slot < BattleSide.MAX_SLOTS)
			{
				displays[slot].UpdateDisplay();
				displays[slot].PlayAnimation("heal");
			}
			
			if (SingleTarget() && splash > 0f)
			{
				FamiliarActor famLeft = targetSide.GetLeftFamiliar(slot);
				
				if (famLeft != null)
				{
					healMult = 1f;
					
					if (spell.type != null)
					{
						foreach (var tgtType in famLeft.familiar.types)
						{
							healMult *= spell.type.HealMultiplier(tgtType);
						}
					}
					
					healing = (int)(heal * healMult * splash);
					
					ApplyHealing(famLeft, healing);
					
					tName = string.IsNullOrEmpty(famLeft.name) ? "(no name)" : famLeft.name;
					
					if (healMult != 1f)
					{
						string potentText;
						
						if (healMult < 0.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily discordant[/b].";
						}
						else if (healMult < 0.8f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]discordant[/b].";
						}
						else if (healMult < 1f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat discordant[/b].";
						}
						else if (healMult <= 1.3f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat resonant[/b].";
						}
						else if (healMult < 1.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]resonant[/b].";
						}
						else
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily resonant[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Healing's splash heals {healing} energy for [b]{tName}[/b]";
					battle.AppendBattleText(text, false);
					
					int slotL = slot - 1;
					
					if (slotL >= 0 && slotL < BattleSide.MAX_SLOTS)
					{
						displays[slotL].UpdateDisplay();
						displays[slotL].PlayAnimation("heal");
					}
				}
				
				FamiliarActor famRight = targetSide.GetRightFamiliar(slot);
				
				if (famRight != null)
				{
					healMult = 1f;
					
					if (spell.type != null)
					{
						foreach (var tgtType in famRight.familiar.types)
						{
							healMult *= spell.type.HealMultiplier(tgtType);
						}
					}
					
					healing = (int)(heal * healMult * splash);
					
					ApplyHealing(famRight, healing);
					
					tName = string.IsNullOrEmpty(famRight.name) ? "(no name)" : famRight.name;
					
					if (healMult != 1f)
					{
						string potentText;
						
						if (healMult < 0.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily discordant[/b].";
						}
						else if (healMult < 0.8f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]discordant[/b].";
						}
						else if (healMult < 1f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat discordant[/b].";
						}
						else if (healMult <= 1.3f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat resonant[/b].";
						}
						else if (healMult < 1.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]resonant[/b].";
						}
						else
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily resonant[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Healing's splash heals {healing} energy for [b]{tName}[/b]";
					battle.AppendBattleText(text, false);
					
					int slotR = slot + 1;
					
					if (slotR >= 0 && slotR < BattleSide.MAX_SLOTS)
					{
						displays[slotR].UpdateDisplay();
						displays[slotR].PlayAnimation("heal");
					}
				}
			}
		}
	}
	
	public void AttackTarget(Projector proj, object target, BattleManager battle)
	{
		int defenseStat = GetDefenseStat(target);
		
		float defFactor = 1f;
		
		string pName = string.IsNullOrEmpty(proj.name) ? "(no name)" : proj.name;
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		float dmgMult = 1f;
		
		if (target is FamiliarActor tFam)
		{
			defFactor = tFam.defenseFactor;
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
			
			if (spell.type != null)
			{
				foreach (var tgtType in tFam.familiar.types)
				{
					dmgMult *= spell.type.DamageMultiplier(tgtType);
				}
			}
		}
		else if (target is Projector tProj)
		{
			tName = string.IsNullOrEmpty(tProj.name) ? "(no name)" : tProj.name;
		}
		
		float raw = (float)(power) / Mathf.Max(defenseStat, 1);
		int damage = dmgMult == 0f ? 0 : Mathf.Max(1, Mathf.RoundToInt((raw / defFactor) * dmgMult));
		
		int energyBefore = 0;
		
		if (target is FamiliarActor famBefore)
		{
			energyBefore = famBefore.currentEnergy;
		}
		else if (target is Projector projBefore)
		{
			energyBefore = projBefore.currentEnergy;
		}
		
		ApplyDamage(target, damage, battle);
		
		if (dmgMult != 1f)
		{
			string potentText;
			
			if (dmgMult == 0f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]immune[/b].";
			}
			else if (dmgMult < 0.6f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily resistant[/b].";
			}
			else if (dmgMult < 0.8f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]resistant[/b].";
			}
			else if (dmgMult < 1f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat resistant[/b].";
			}
			else if (dmgMult <= 1.3f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat vulnerable[/b].";
			}
			else if (dmgMult < 1.6f)
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]vulnerable[/b].";
			}
			else
			{
				potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily vulnerable[/b].";
			}
			
			battle.AppendBattleText(potentText, false);
		}
		
		string text = $"[b]{pName}[/b] deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
		battle.AppendBattleText(text, false);
		
		if (drain > 0f)
		{
			int actual = Mathf.Min(damage, energyBefore);
			int drainHeal = Mathf.RoundToInt(actual * drain);
			
			if (drainHeal > 0)
			{
				proj.currentEnergy = Mathf.Min(proj.currentEnergy + drainHeal, proj.maxEnergy);
				
				text = $"[b]{pName}[/b] drains {drainHeal} energy from {tEnemyPrefix}[b]{tName}[/b].";
				battle.AppendBattleText(text, false);
			}
		}
		
		if (target is FamiliarActor fam2)
		{
			BattleSide targetSide = fam2.side;
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(targetSide);
			
			int slot = targetSide.GetSlotIndex(fam2);
			
			if (slot >= 0 && slot < BattleSide.MAX_SLOTS)
			{
				displays[slot].UpdateDisplay();
				displays[slot].PlayAnimation("damage");
			}
			
			if (!fam2.isAlive)
			{
				if (slot != -1)
				{
					targetSide.ClearSlot(slot);
					battle.InvalidateFamiliarCommands(fam2, this);
					
					FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
					famDisplays[slot].PlayExit("eliminate");
					
					string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
					text = $"{fEnemyPrefix2}[b]{fam2.name}[/b] was eliminated";
					battle.AppendBattleText(text, false);
					
					if (!battle.isProjectorEncounter && fam2.side == battle.enemySide)
					{
						battle.defeatedFamiliars.Add(fam2.familiar);
					}
				}
			}
			
			if (SingleTarget() && splash > 0f)
			{
				FamiliarActor famLeft = fam2.side.GetLeftFamiliar(slot);
				
				if (famLeft != null)
				{
					int defenseStatLeft = GetDefenseStat(famLeft);
					defFactor = famLeft.defenseFactor;
					
					dmgMult = 1f;
					
					if (spell.type != null)
					{
						foreach (var tgtType in famLeft.familiar.types)
						{
							dmgMult *= spell.type.DamageMultiplier(tgtType);
						}
					}
					
					raw = (float)(power * splash) / Mathf.Max(defenseStatLeft, 1);
					damage = dmgMult == 0f ? 0 : Mathf.Max(1, Mathf.RoundToInt((raw / defFactor) * dmgMult));
					
					energyBefore = famLeft.currentEnergy;
					
					ApplyDamage(famLeft, damage, battle);
					
					tName = string.IsNullOrEmpty(famLeft.name) ? "(no name)" : famLeft.name;
					
					if (dmgMult != 1f)
					{
						string potentText;
						
						if (dmgMult == 0f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]immune[/b].";
						}
						else if (dmgMult < 0.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily resistant[/b].";
						}
						else if (dmgMult < 0.8f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]resistant[/b].";
						}
						else if (dmgMult < 1f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat resistant[/b].";
						}
						else if (dmgMult <= 1.3f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat vulnerable[/b].";
						}
						else if (dmgMult < 1.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]vulnerable[/b].";
						}
						else
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily vulnerable[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Attack's splash deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
					battle.AppendBattleText(text, false);
					
					if (drain > 0f)
					{
						int actual = Mathf.Min(damage, energyBefore);
						int drainHeal = Mathf.RoundToInt(actual * drain);
						
						if (drainHeal > 0)
						{
							proj.currentEnergy = Mathf.Min(proj.currentEnergy + drainHeal, proj.maxEnergy);
							
							text = $"[b]{pName}[/b] drains {drainHeal} energy from {tEnemyPrefix}[b]{tName}[/b].";
							battle.AppendBattleText(text, false);
						}
					}
					
					int slotL = slot - 1;
					
					if (slotL >= 0 && slotL < BattleSide.MAX_SLOTS)
					{
						displays[slotL].UpdateDisplay();
						displays[slotL].PlayAnimation("damage");
					}
					
					if (!famLeft.isAlive)
					{
						if (slotL != -1)
						{
							targetSide.ClearSlot(slotL);
							battle.InvalidateFamiliarCommands(famLeft, this);
							
							FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
							famDisplays[slotL].PlayExit("eliminate");
							
							string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
							text = $"{fEnemyPrefix2}[b]{famLeft.name}[/b] was eliminated";
							battle.AppendBattleText(text, false);
							
							if (!battle.isProjectorEncounter && famLeft.side == battle.enemySide)
							{
								battle.defeatedFamiliars.Add(famLeft.familiar);
							}
						}
					}
				}
				
				FamiliarActor famRight = fam2.side.GetRightFamiliar(slot);
				
				if (famRight != null)
				{
					int defenseStatRight = GetDefenseStat(famRight);
					defFactor = famRight.defenseFactor;
					
					dmgMult = 1f;
					
					if (spell.type != null)
					{
						foreach (var tgtType in famRight.familiar.types)
						{
							dmgMult *= spell.type.DamageMultiplier(tgtType);
						}
					}
					
					raw = (float)(power * splash) / Mathf.Max(defenseStatRight, 1);
					damage = dmgMult == 0f ? 0 : Mathf.Max(1, Mathf.RoundToInt((raw / defFactor) * dmgMult));
					
					energyBefore = famRight.currentEnergy;
					
					ApplyDamage(famRight, damage, battle);
					
					tName = string.IsNullOrEmpty(famRight.name) ? "(no name)" : famRight.name;
					
					if (dmgMult != 1f)
					{
						string potentText;
						
						if (dmgMult == 0f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]immune[/b].";
						}
						else if (dmgMult < 0.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily resistant[/b].";
						}
						else if (dmgMult < 0.8f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]resistant[/b].";
						}
						else if (dmgMult < 1f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat resistant[/b].";
						}
						else if (dmgMult <= 1.3f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]somewhat vulnerable[/b].";
						}
						else if (dmgMult < 1.6f)
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]vulnerable[/b].";
						}
						else
						{
							potentText = $"{tEnemyPrefix}[b]{tName}[/b] was [b]heavily vulnerable[/b].";
						}
						
						battle.AppendBattleText(potentText, false);
					}
					
					text = $"Attack's splash deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
					battle.AppendBattleText(text, false);
					
					if (drain > 0f)
					{
						int actual = Mathf.Min(damage, energyBefore);
						int drainHeal = Mathf.RoundToInt(actual * drain);
						
						if (drainHeal > 0)
						{
							proj.currentEnergy = Mathf.Min(proj.currentEnergy + drainHeal, proj.maxEnergy);
							
							text = $"[b]{pName}[/b] drains {drainHeal} energy from {tEnemyPrefix}[b]{tName}[/b].";
							battle.AppendBattleText(text, false);
						}
					}
					
					int slotR = slot + 1;
					
					if (slotR >= 0 && slotR < BattleSide.MAX_SLOTS)
					{
						displays[slotR].UpdateDisplay();
						displays[slotR].PlayAnimation("damage");
					}
					
					if (!famRight.isAlive)
					{
						if (slotR != -1)
						{
							targetSide.ClearSlot(slotR);
							battle.InvalidateFamiliarCommands(famRight, this);
							
							FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
							famDisplays[slotR].PlayExit("eliminate");
							
							string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
							text = $"{fEnemyPrefix2}[b]{famRight.name}[/b] was eliminated";
							battle.AppendBattleText(text, false);
							
							if (!battle.isProjectorEncounter && famRight.side == battle.enemySide)
							{
								battle.defeatedFamiliars.Add(famRight.familiar);
							}
						}
					}
				}
			}
		}
		else if (target is Projector tProj)
		{
			ProjectorDisplay display = sourceSide == battle.playerSide ? battle.projectorDisplayE : battle.projectorDisplayP;
			display.PlayAnimation("damage");
			display.UpdateDisplay();
			
			if (tProj.currentEnergy <= 0)
			{
				text = $"[b]{tProj.name}'s[/b] Energy was reduced to 0";
				battle.AppendBattleText(text, false);
			}
		}
	}
	
	public void DefendTarget(object target, float defFactor, BattleManager battle)
	{
		if (defFactor <= 0)
		{
			GD.Print($"BattleCommand: invalid defense factor ({defFactor})");
			battle.AppendBattleText($"Skill Error: invalid defense factor ({defFactor})", false);
			return;
		}
		
		if (target is Projector tProj)
		{
			GD.Print($"BattleCommand: invalid defense target ({tProj.name})");
			battle.AppendBattleText($"Skill Error: invalid defense target ({tProj.name})", false);
			return;
		}
		
		string pName = "(no name)";
		
		if (source is Projector proj)
		{
			pName = string.IsNullOrEmpty(proj.name) ? "(no name)" : proj.name;
		}
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		if (target is FamiliarActor tFam)
		{
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
			
			if (defFactor > 1f)
			{
				tFam.defenseFactor = Mathf.Max(defFactor, tFam.defenseFactor);
			}
			else if (defFactor < 1f && defFactor > 0f)
			{
				tFam.defenseFactor = Mathf.Min(defFactor, tFam.defenseFactor);
			}
		}
		
		string defDescription = "";
		
		if (defFactor >= 2.25f)
		{
			defDescription = "greatly defended";
		}
		else if (defFactor >= 1.75f && defFactor < 2.25f)
		{
			defDescription = "defended";
		}
		else if (defFactor > 1f && defFactor < 1.75f)
		{
			defDescription = "moderately defended";
		}
		else if (defFactor >= 0.5f && defFactor < 1f)
		{
			defDescription = "vulnerable";
		}
		else if (defFactor > 0f && defFactor < 0.5f)
		{
			defDescription = "greatly vulnerable";
		}
		
		if (defFactor != 1f)
		{
			string text = $"[b]{pName}[/b] makes {tEnemyPrefix}[b]{tName}[/b] {defDescription}.";
			battle.AppendBattleText(text, false);
		}
	}
	
	public void ModifyTarget(object target, StatEffect effect, int bonus, float chance, BattleManager battle)
	{
		if (target is not FamiliarActor fam)
		{
			return;
		}
		
		if (!fam.isAlive)
		{
			return;
		}
		
		string enemyPrefix = fam.side == battle.enemySide ? "Enemy " : "";
		string name = string.IsNullOrEmpty(fam.name) ? "(no name)" : fam.name;
		//string dir = bonus > 0 ? "raised" : "lowered";
		
		if (chance < 1f && GD.Randf() > chance)
		{
			battle.AppendBattleText($"Spell failed to modify {enemyPrefix}[b]{name}[/b]'s stats.", false);
			return;
		}
		
		//if (effect == StatEffect.PAttack || effect == StatEffect.AllAttack || effect == StatEffect.AllPhysical || effect == StatEffect.AllStats)
		if (pAttackMod != 0)
		{
			int original = fam.pAttackBonus;
			fam.pAttackBonus = Mathf.Clamp(fam.pAttackBonus + pAttackMod, -5, 5);
			string dir = pAttackMod > 0 ? "raised" : "lowered";
			
			if (original != fam.pAttackBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical attack {dir} by {Mathf.Abs(fam.pAttackBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical attack was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.MAttack || effect == StatEffect.AllAttack || effect == StatEffect.AllMagical || effect == StatEffect.AllStats)
		if (mAttackMod != 0)
		{
			int original = fam.mAttackBonus;
			fam.mAttackBonus = Mathf.Clamp(fam.mAttackBonus + mAttackMod, -5, 5);
			string dir = mAttackMod > 0 ? "raised" : "lowered";
			
			if (original != fam.mAttackBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical attack {dir} by {Mathf.Abs(fam.mAttackBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical attack was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.PDefense || effect == StatEffect.AllDefense || effect == StatEffect.AllPhysical || effect == StatEffect.AllStats)
		if (pDefenseMod != 0)
		{
			int original = fam.pDefenseBonus;
			fam.pDefenseBonus = Mathf.Clamp(fam.pDefenseBonus + pDefenseMod, -5, 5);
			string dir = pDefenseMod > 0 ? "raised" : "lowered";
			
			if (original != fam.pDefenseBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical defense {dir} by {Mathf.Abs(fam.pDefenseBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical defense was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.MDefense || effect == StatEffect.AllDefense || effect == StatEffect.AllMagical || effect == StatEffect.AllStats)
		if (mDefenseMod != 0)
		{
			int original = fam.mDefenseBonus;
			fam.mDefenseBonus = Mathf.Clamp(fam.mDefenseBonus + mDefenseMod, -5, 5);
			string dir = mDefenseMod > 0 ? "raised" : "lowered";
			
			if (original != fam.mDefenseBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical defense {dir} by {Mathf.Abs(fam.mDefenseBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical defense was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.Speed || effect == StatEffect.AllStats)
		if (speedMod != 0)
		{
			int original = fam.speedBonus;
			fam.speedBonus = Mathf.Clamp(fam.speedBonus + speedMod, -5, 5);
			string dir = speedMod > 0 ? "raised" : "lowered";
			
			if (original != fam.speedBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s speed {dir} by {Mathf.Abs(fam.speedBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s speed was unchanged.", false);
			}
		}
	}
	
	public void ApplyHealing(object target, int amount)
	{
		if (amount <= 0)
		{
			return;
		}
		
		if (target is not FamiliarActor fam)
		{
			return;
		}
		
		fam.Heal(amount);
	}
	
	public void ApplyDamage(object target, int amount, BattleManager battle)
	{
		if (amount <= 0)
		{
			return;
		}
		
		if (target is FamiliarActor fam)
		{
			fam.Damage(amount);
		}
		else if (target is Projector proj)
		{
			proj.Damage(amount);
		}
	}
	
	public void AssignSpell(RSpellData spl)
	{
		spell = spl;
		
		spellPattern = spell.spellPattern;
		
		cost = spell.cost;
		
		isMagicTarget = spell.isMagicalDefense;
		
		power = spell.power;
		splash = spell.splashFactor;
		
		heal = spell.healPower;
		
		defenseTarget = spell.defenseFactorOnTarget;
		
		statEffect = spl.statEffect;
		statMod = spl.statMod;
		pAttackMod = spl.pAttackMod;
		mAttackMod = spl.mAttackMod;
		pDefenseMod = spl.pDefenseMod;
		mDefenseMod = spl.mDefenseMod;
		speedMod = spl.speedMod;
		modChance = spl.modChance;
	}
	
	public bool SingleTarget()
	{
		return spellPattern == TargetPattern.OneAlly || spellPattern == TargetPattern.OneEnemy;
	}
	
	public bool MultiTarget()
	{
		return spellPattern == TargetPattern.AllAllies || spellPattern == TargetPattern.AllEnemies || spellPattern == TargetPattern.AllUnits;
	}
	
	public bool OpenTarget()
	{
		return spellPattern != TargetPattern.OneAlly && spellPattern != TargetPattern.OneEnemy;
	}
	
	public bool HasStatMods() => pAttackMod != 0 || mAttackMod != 0 || pDefenseMod != 0 || mDefenseMod != 0 || speedMod != 0;
}

public partial class ItemCommand : BattleCommand
{
	public RItemData item {get; set;}
	public ItemInstance unique {get; set;}
	
	public TargetPattern itemPattern {get; set;}
	
	public int power {get; set;} = 0;
	public float splash {get; set;} = 0f;
	
	public int heal {get; set;} = 0;
	
	public float defenseTarget {get; set;} = 1f;
	
	public bool isMagicTarget {get; set;} = false;
	
	public StatEffect statEffect {get; set;} = StatEffect.None;
	public int statMod {get; set;} = 0;
	public int pAttackMod {get; set;} = 0;
	public int mAttackMod {get; set;} = 0;
	public int pDefenseMod {get; set;} = 0;
	public int mDefenseMod {get; set;} = 0;
	public int speedMod {get; set;} = 0;
	public float modChance {get; set;} = 0f;
	
	public override void Execute(BattleManager battle)
	{
		if (source is not Projector proj || !SufficientQuantity(battle.session))
		{
			isValid = false;
			return;
		}
		
		if (!OpenTarget() && !IsUsableTarget(target))
		{
			target = null;
			Retarget(battle);
			
			if (!IsUsableTarget(target))
			{
				battle.AppendBattleText("No target available");
				return;
			}
		}
		
		battle.AppendBattleText($"[b]{proj.name}[/b] uses [b]{item.name}[/b]...");
		
		if (!battle.session.TryUseItem(item, unique))
		{
			battle.AppendBattleText($"[b]{proj.name}[/b] doesn't have enough.", false);
			return;
		}
		
		if (SingleTarget())
		{
			if (power > 0)
			{
				AttackTarget(proj, target, battle);
			}
			
			if (heal > 0)
			{
				HealTarget(proj, target, battle);
			}
			
			if (defenseTarget != 1f)
			{
				DefendTarget(target, defenseTarget, battle);
			}
			
			//if (statEffect != StatEffect.None && statMod != 0 && modChance > 0f)
			if (HasStatMods() && modChance > 0f)
			{
				ModifyTarget(target, statEffect, statMod, modChance, battle);
			}
		}
		else if (MultiTarget())
		{
			Godot.Collections.Array<RefCounted> targets = new();
			
			if (itemPattern == TargetPattern.AllAllies || itemPattern == TargetPattern.AllUnits)
			{
				if (item.familiarUsable)
				{
					foreach (var fam in sourceSide.GetFamiliarList())
					{
						targets.Add(fam);
					}
				}
				
				if (item.projectorUsable)
				{
					targets.Add(source as Projector);
				}
			}
			
			if (itemPattern == TargetPattern.AllEnemies || itemPattern == TargetPattern.AllUnits)
			{
				BattleSide enemySide = sourceSide == battle.playerSide ? battle.enemySide : battle.playerSide;
				
				if (item.familiarUsable)
				{
					foreach (var fam in enemySide.GetFamiliarList())
					{
						targets.Add(fam);
					}
				}
				
				if (item.projectorUsable && enemySide.CountActiveFamiliars() == 0 && enemySide.projector != null && enemySide.projector.currentEnergy > 0)
				{
					targets.Add(enemySide.projector);
				}
			}
			
			if (power > 0)
			{
				foreach (var t in targets)
				{
					AttackTarget(proj, t, battle);
				}
			}
			
			if (heal > 0)
			{
				foreach (var t in targets)
				{
					HealTarget(proj, t, battle);
				}
			}
			
			if (defenseTarget != 1f)
			{
				foreach (var t in targets)
				{
					DefendTarget(t, defenseTarget, battle);
				}
			}
			
			//if (statEffect != StatEffect.None && statMod != 0 && modChance > 0f)
			if (HasStatMods() && modChance > 0f)
			{
				foreach (var t in targets)
				{
					ModifyTarget(t, statEffect, statMod, modChance, battle);
				}
			}
		}
		
		battle.RefreshAllDisplays();
		
		GD.Print($"Execute {GetType().Name} source={(source as Projector).name}");
	}
	
	public override void Retarget(BattleManager battle)
	{
		if (OpenTarget())
		{
			return;
		}
		
		if (itemPattern == TargetPattern.OneAlly)
		{
			if (item.familiarUsable && sourceSide.CountActiveFamiliars() > 0)
			{
				Godot.Collections.Array<FamiliarActor> famList = sourceSide.GetFamiliarList();
				
				int idx = (int)(GD.Randi() % famList.Count);
				
				target = famList[idx];
			}
			else if (item.projectorUsable)
			{
				target = sourceSide.projector;
			}
			else
			{
				isValid = false;
			}
		}
		else if (itemPattern == TargetPattern.OneEnemy)
		{
			BattleSide enemySide = sourceSide == battle.playerSide ? battle.enemySide : battle.playerSide;
			
			if (item.familiarUsable && enemySide.CountActiveFamiliars() > 0)
			{
				Godot.Collections.Array<FamiliarActor> famList = enemySide.GetFamiliarList();
				
				int idx = (int)(GD.Randi() % famList.Count);
				
				target = famList[idx];
			}
			else if (item.projectorUsable && enemySide.projector != null && enemySide.projector.currentEnergy > 0)
			{
				target = enemySide.projector;
			}
			else
			{
				isValid = false;
			}
		}
	}
	
	public bool IsUsableTarget(object target)
	{
		if (!item.battleUsable)
		{
			return false;
		}
		
		if (item.familiarUsable && target is FamiliarActor fam)
		{
			return fam.isAlive && fam.side != null && fam.side.GetSlotIndex(fam) >= 0;
		}
		if (item.projectorUsable && target is Projector proj)
		{
			return proj.currentEnergy > 0;
		}
		
		return false;
	}
	
	public int GetDefenseStat(object target)
	{
		if (target is FamiliarActor fam)
		{
			return isMagicTarget ? fam.ModMDefense() : fam.ModPDefense();
		}
		
		int level = 1;
		
		if (target is Projector proj)
		{
			level = proj.level;
		}
		
		return Mathf.Max(level, 1);
	}
	
	public void HealTarget(Projector proj, object target, BattleManager battle)
	{
		string pName = string.IsNullOrEmpty(proj.name) ? "(no name)" : proj.name;
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		if (target is FamiliarActor tFam)
		{
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
		}
		else if (target is Projector tProj)
		{
			tName = string.IsNullOrEmpty(tProj.name) ? "(no name)" : tProj.name;
		}
		
		int healing = heal;
		
		ApplyHealing(target, healing);
		
		string text = $"[b]{pName}[/b] heals {healing} energy for {tEnemyPrefix}[b]{tName}[/b]";
		battle.AppendBattleText(text, false);
		
		if (target is FamiliarActor fam2)
		{
			BattleSide targetSide = fam2.side;
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(targetSide);
			
			int slot = targetSide.GetSlotIndex(fam2);
			
			if (slot >= 0 && slot < BattleSide.MAX_SLOTS)
			{
				displays[slot].UpdateDisplay();
				displays[slot].PlayAnimation("heal");
			}
			
			if (SingleTarget() && splash > 0f)
			{
				FamiliarActor famLeft = targetSide.GetLeftFamiliar(slot);
				
				if (famLeft != null)
				{
					healing = (int)(heal * splash);
					
					ApplyHealing(famLeft, healing);
					
					tName = string.IsNullOrEmpty(famLeft.name) ? "(no name)" : famLeft.name;
					
					text = $"Healing's splash heals {healing} energy for [b]{tName}[/b]";
					battle.AppendBattleText(text, false);
					
					int slotL = slot - 1;
					
					if (slotL >= 0 && slotL < BattleSide.MAX_SLOTS)
					{
						displays[slotL].UpdateDisplay();
						displays[slotL].PlayAnimation("heal");
					}
				}
				
				FamiliarActor famRight = targetSide.GetRightFamiliar(slot);
				
				if (famRight != null)
				{
					healing = (int)(heal * splash);
					
					ApplyHealing(famRight, healing);
					
					tName = string.IsNullOrEmpty(famRight.name) ? "(no name)" : famRight.name;
					
					text = $"Healing's splash heals {healing} energy for [b]{tName}[/b]";
					battle.AppendBattleText(text, false);
					
					int slotR = slot + 1;
					
					if (slotR >= 0 && slotR < BattleSide.MAX_SLOTS)
					{
						displays[slotR].UpdateDisplay();
						displays[slotR].PlayAnimation("heal");
					}
				}
			}
		}
		else if (target is Projector tProj)
		{
			ProjectorDisplay display = ReferenceEquals(tProj, battle.playerSide.projector) ? battle.projectorDisplayP : battle.projectorDisplayE;
			display.PlayAnimation("heal");
			display.UpdateDisplay();
		}
	}
	
	public void AttackTarget(Projector proj, object target, BattleManager battle)
	{
		int defenseStat = GetDefenseStat(target);
		
		float defFactor = 1f;
		
		string pName = string.IsNullOrEmpty(proj.name) ? "(no name)" : proj.name;
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		if (target is FamiliarActor tFam)
		{
			defFactor = tFam.defenseFactor;
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
		}
		else if (target is Projector tProj)
		{
			tName = string.IsNullOrEmpty(tProj.name) ? "(no name)" : tProj.name;
		}
		
		float raw = (float)(power) / Mathf.Max(defenseStat, 1);
		int damage = Mathf.Max(1, Mathf.RoundToInt(raw / defFactor));
		
		ApplyDamage(target, damage, battle);
		
		string text = $"[b]{pName}[/b] deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
		battle.AppendBattleText(text, false);
		
		if (target is FamiliarActor fam2)
		{
			BattleSide targetSide = fam2.side;
			FamiliarDisplay[] displays = battle.GetFamiliarDisplays(targetSide);
			
			int slot = targetSide.GetSlotIndex(fam2);
			
			if (slot >= 0 && slot < BattleSide.MAX_SLOTS)
			{
				displays[slot].UpdateDisplay();
				displays[slot].PlayAnimation("damage");
			}
			
			if (!fam2.isAlive)
			{
				if (slot != -1)
				{
					targetSide.ClearSlot(slot);
					battle.InvalidateFamiliarCommands(fam2, this);
					
					FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
					famDisplays[slot].PlayExit("eliminate");
					
					string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
					text = $"{fEnemyPrefix2}[b]{fam2.name}[/b] was eliminated";
					battle.AppendBattleText(text, false);
					
					if (!battle.isProjectorEncounter && fam2.side == battle.enemySide)
					{
						battle.defeatedFamiliars.Add(fam2.familiar);
					}
				}
			}
			
			if (SingleTarget() && splash > 0f)
			{
				FamiliarActor famLeft = fam2.side.GetLeftFamiliar(slot);
				
				if (famLeft != null)
				{
					int defenseStatLeft = GetDefenseStat(famLeft);
					defFactor = famLeft.defenseFactor;
					
					raw = (float)(power * splash) / Mathf.Max(defenseStatLeft, 1);
					damage = Mathf.Max(1, Mathf.RoundToInt(raw / defFactor));
					
					ApplyDamage(famLeft, damage, battle);
					
					tName = string.IsNullOrEmpty(famLeft.name) ? "(no name)" : famLeft.name;
					
					text = $"Attack's splash deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
					battle.AppendBattleText(text, false);
					
					int slotL = slot - 1;
					
					if (slotL >= 0 && slotL < BattleSide.MAX_SLOTS)
					{
						displays[slotL].UpdateDisplay();
						displays[slotL].PlayAnimation("damage");
					}
					
					if (!famLeft.isAlive)
					{
						if (slotL != -1)
						{
							targetSide.ClearSlot(slotL);
							battle.InvalidateFamiliarCommands(famLeft, this);
							
							FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
							famDisplays[slotL].PlayExit("eliminate");
							
							string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
							text = $"{fEnemyPrefix2}[b]{famLeft.name}[/b] was eliminated";
							battle.AppendBattleText(text, false);
							
							if (!battle.isProjectorEncounter && famLeft.side == battle.enemySide)
							{
								battle.defeatedFamiliars.Add(famLeft.familiar);
							}
						}
					}
				}
				
				FamiliarActor famRight = fam2.side.GetRightFamiliar(slot);
				
				if (famRight != null)
				{
					int defenseStatRight = GetDefenseStat(famRight);
					defFactor = famRight.defenseFactor;
					
					raw = (float)(power * splash) / Mathf.Max(defenseStatRight, 1);
					damage = Mathf.Max(1, Mathf.RoundToInt(raw / defFactor));
					
					ApplyDamage(famRight, damage, battle);
					
					tName = string.IsNullOrEmpty(famRight.name) ? "(no name)" : famRight.name;
					
					text = $"Attack's splash deals {damage} damage to {tEnemyPrefix}[b]{tName}[/b].";
					battle.AppendBattleText(text, false);
					
					int slotR = slot + 1;
					
					if (slotR >= 0 && slotR < BattleSide.MAX_SLOTS)
					{
						displays[slotR].UpdateDisplay();
						displays[slotR].PlayAnimation("damage");
					}
					
					if (!famRight.isAlive)
					{
						if (slotR != -1)
						{
							targetSide.ClearSlot(slotR);
							battle.InvalidateFamiliarCommands(famRight, this);
							
							FamiliarDisplay[] famDisplays = targetSide == battle.playerSide ? battle.famDisplaysP : battle.famDisplaysE;
							famDisplays[slotR].PlayExit("eliminate");
							
							string fEnemyPrefix2 = targetSide == battle.enemySide ? "Enemy " : "";
							text = $"{fEnemyPrefix2}[b]{famRight.name}[/b] was eliminated";
							battle.AppendBattleText(text, false);
							
							if (!battle.isProjectorEncounter && famRight.side == battle.enemySide)
							{
								battle.defeatedFamiliars.Add(famRight.familiar);
							}
						}
					}
				}
			}
		}
		else if (target is Projector tProj)
		{
			ProjectorDisplay display = sourceSide == battle.playerSide ? battle.projectorDisplayE : battle.projectorDisplayP;
			display.PlayAnimation("damage");
			display.UpdateDisplay();
			
			if (tProj.currentEnergy <= 0)
			{
				text = $"[b]{tProj.name}'s[/b] Energy was reduced to 0";
				battle.AppendBattleText(text, false);
			}
		}
	}
	
	public void DefendTarget(object target, float defFactor, BattleManager battle)
	{
		if (defFactor <= 0)
		{
			GD.Print($"BattleCommand: invalid defense factor ({defFactor})");
			battle.AppendBattleText($"Skill Error: invalid defense factor ({defFactor})", false);
			return;
		}
		
		if (target is Projector tProj)
		{
			GD.Print($"BattleCommand: invalid defense target ({tProj.name})");
			battle.AppendBattleText($"Skill Error: invalid defense target ({tProj.name})", false);
			return;
		}
		
		string pName = "(no name)";
		
		if (source is Projector proj)
		{
			pName = string.IsNullOrEmpty(proj.name) ? "(no name)" : proj.name;
		}
		
		string tName = "(no name)";
		string tEnemyPrefix = "";
		
		if (target is FamiliarActor tFam)
		{
			tName = string.IsNullOrEmpty(tFam.name) ? "(no name)" : tFam.name;
			tEnemyPrefix = tFam.side == battle.enemySide ? "Enemy " : "";
			
			if (defFactor > 1f)
			{
				tFam.defenseFactor = Mathf.Max(defFactor, tFam.defenseFactor);
			}
			else if (defFactor < 1f && defFactor > 0f)
			{
				tFam.defenseFactor = Mathf.Min(defFactor, tFam.defenseFactor);
			}
		}
		
		string defDescription = "";
		
		if (defFactor >= 2.25f)
		{
			defDescription = "greatly defended";
		}
		else if (defFactor >= 1.75f && defFactor < 2.25f)
		{
			defDescription = "defended";
		}
		else if (defFactor > 1f && defFactor < 1.75f)
		{
			defDescription = "moderately defended";
		}
		else if (defFactor >= 0.5f && defFactor < 1f)
		{
			defDescription = "vulnerable";
		}
		else if (defFactor > 0f && defFactor < 0.5f)
		{
			defDescription = "greatly vulnerable";
		}
		
		if (defFactor != 1f)
		{
			string text = $"[b]{pName}[/b] makes {tEnemyPrefix}[b]{tName}[/b] {defDescription}.";
			battle.AppendBattleText(text, false);
		}
	}
	
	public void ModifyTarget(object target, StatEffect effect, int bonus, float chance, BattleManager battle)
	{
		if (target is not FamiliarActor fam)
		{
			return;
		}
		
		if (!fam.isAlive)
		{
			return;
		}
		
		string enemyPrefix = fam.side == battle.enemySide ? "Enemy " : "";
		string name = string.IsNullOrEmpty(fam.name) ? "(no name)" : fam.name;
		//string dir = bonus > 0 ? "raised" : "lowered";
		
		if (chance < 1f && GD.Randf() > chance)
		{
			battle.AppendBattleText($"Item failed to modify {enemyPrefix}[b]{name}[/b]'s stats.", false);
			return;
		}
		
		//if (effect == StatEffect.PAttack || effect == StatEffect.AllAttack || effect == StatEffect.AllPhysical || effect == StatEffect.AllStats)
		if (pAttackMod != 0)
		{
			int original = fam.pAttackBonus;
			fam.pAttackBonus = Mathf.Clamp(fam.pAttackBonus + pAttackMod, -5, 5);
			string dir = pAttackMod > 0 ? "raised" : "lowered";
			
			if (original != fam.pAttackBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical attack {dir} by {Mathf.Abs(fam.pAttackBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical attack was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.MAttack || effect == StatEffect.AllAttack || effect == StatEffect.AllMagical || effect == StatEffect.AllStats)
		if (mAttackMod != 0)
		{
			int original = fam.mAttackBonus;
			fam.mAttackBonus = Mathf.Clamp(fam.mAttackBonus + mAttackMod, -5, 5);
			string dir = mAttackMod > 0 ? "raised" : "lowered";
			
			if (original != fam.mAttackBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical attack {dir} by {Mathf.Abs(fam.mAttackBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical attack was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.PDefense || effect == StatEffect.AllDefense || effect == StatEffect.AllPhysical || effect == StatEffect.AllStats)
		if (pDefenseMod != 0)
		{
			int original = fam.pDefenseBonus;
			fam.pDefenseBonus = Mathf.Clamp(fam.pDefenseBonus + pDefenseMod, -5, 5);
			string dir = pDefenseMod > 0 ? "raised" : "lowered";
			
			if (original != fam.pDefenseBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical defense {dir} by {Mathf.Abs(fam.pDefenseBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s physical defense was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.MDefense || effect == StatEffect.AllDefense || effect == StatEffect.AllMagical || effect == StatEffect.AllStats)
		if (mDefenseMod != 0)
		{
			int original = fam.mDefenseBonus;
			fam.mDefenseBonus = Mathf.Clamp(fam.mDefenseBonus + mDefenseMod, -5, 5);
			string dir = mDefenseMod > 0 ? "raised" : "lowered";
			
			if (original != fam.mDefenseBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical defense {dir} by {Mathf.Abs(fam.mDefenseBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s magical defense was unchanged.", false);
			}
		}
		
		//if (effect == StatEffect.Speed || effect == StatEffect.AllStats)
		if (speedMod != 0)
		{
			int original = fam.speedBonus;
			fam.speedBonus = Mathf.Clamp(fam.speedBonus + speedMod, -5, 5);
			string dir = speedMod > 0 ? "raised" : "lowered";
			
			if (original != fam.speedBonus)
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s speed {dir} by {Mathf.Abs(fam.speedBonus - original)}", false);
			}
			else
			{
				battle.AppendBattleText($"{enemyPrefix}[b]{name}[/b]'s speed was unchanged.", false);
			}
		}
	}
	
	public void ApplyHealing(object target, int amount)
	{
		if (amount <= 0)
		{
			return;
		}
		
		if (target is FamiliarActor fam)
		{
			fam.Heal(amount);
		}
		else if (target is Projector proj)
		{
			proj.Restore(amount);
		}
	}
	
	public void ApplyDamage(object target, int amount, BattleManager battle)
	{
		if (amount <= 0)
		{
			return;
		}
		
		if (target is FamiliarActor fam)
		{
			fam.Damage(amount);
		}
		else if (target is Projector proj)
		{
			proj.Damage(amount);
		}
	}
	
	public void AssignItem(RItemData it, ItemInstance unq)
	{
		item = it;
		unique = unq;
		
		itemPattern = item.itemPattern;
		
		isMagicTarget = item.isMagicalDefense;
		
		power = item.power;
		splash = item.splashFactor;
		
		heal = item.healPower;
		
		defenseTarget = item.defenseFactorOnTarget;
		
		statEffect = it.statEffect;
		statMod = it.statMod;
		pAttackMod = it.pAttackMod;
		mAttackMod = it.mAttackMod;
		pDefenseMod = it.pDefenseMod;
		mDefenseMod = it.mDefenseMod;
		speedMod = it.speedMod;
		modChance = it.modChance;
	}
	
	public bool SingleTarget()
	{
		return itemPattern == TargetPattern.OneAlly || itemPattern == TargetPattern.OneEnemy;
	}
	
	public bool MultiTarget()
	{
		return itemPattern == TargetPattern.AllAllies || itemPattern == TargetPattern.AllEnemies || itemPattern == TargetPattern.AllUnits;
	}
	
	public bool OpenTarget()
	{
		return itemPattern != TargetPattern.OneAlly && itemPattern != TargetPattern.OneEnemy;
	}
	
	public bool SufficientQuantity(GameSession session)
	{
		if (item.stackable)
		{
			string id = item.id;
			
			return (session.itemStacks.TryGetValue(id, out int n) ? n : 0) > 0;
		}
		else if (unique != null)
		{
			return unique.usesLeft > 0;
		}
		
		return false;
	}
	
	public bool HasStatMods() => pAttackMod != 0 || mAttackMod != 0 || pDefenseMod != 0 || mDefenseMod != 0 || speedMod != 0;
}

public partial class EscapeCommand : BattleCommand
{
	public override void Execute(BattleManager battle)
	{
		if (source is not Projector proj)
		{
			return;
		}
		
		if (battle.isProjectorEncounter)
		{
			battle.AppendBattleText($"[b]{proj.name}[/b] cannot flee from enemy projector.");
			return;
		}
		
		battle.AppendBattleText($"[b]{proj.name}[/b] attempts to escape...");
		
		int roll = (int)(GD.Randi() % 2);
		
		if (roll == 1)
		{
			battle.AppendBattleText($"[b]{proj.name}[/b] successfully escapes.", false);
			
			foreach (var fam in battle.playerSide.GetFamiliarList())
			{
				battle.InvalidateFamiliarCommands(fam);
			}
			
			foreach (var fam in battle.enemySide.GetFamiliarList())
			{
				battle.InvalidateFamiliarCommands(fam);
			}
			
			battle.SetBattleState(BattleManager.BattleState.Escape);
		}
		else
		{
			battle.AppendBattleText("And fails.", false);
		}
	}
}
