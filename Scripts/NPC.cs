using Godot;
using System;

public partial class NPC : CharacterBody2D
{
	[Export] public Godot.Collections.Array<string> requireFlags {get; set;} = new();
	[Export] public Godot.Collections.Array<string> hideFlags {get; set;} = new();
	
	[Export] public REncounterData encounter {get; set;}
	[Export] public bool isBattleable {get; set;} = false;
	[Export] public string battleFlag {get; set;} = "";

	[Export] public string name {get; set;} = "";
	[Export] public Godot.Collections.Dictionary<string, RDialog> dialogs {get; set;}
	[Export] public string startDialogId {get; set;} = "";
	
	[Export] public RStoryEvent dialogEvent {get; set;}
	
	[Export] public PackedScene battleScene {get; set;}
	
	[Export] public SpriteFrames altSprite {get; set;}
	public AnimatedSprite2D sprite;
	[Export] public bool mirrored = false;
	
	public Vector2 facing = Vector2.Down;
	public string animState = "idle";
	
	public override void _Ready()
	{
		sprite = GetNode<AnimatedSprite2D>("AnimatedSprite2D");
		
		GameSession session = GetNode<GameSession>("/root/GameSession");
		
		bool show = true;
		
		foreach (var flag in requireFlags)
		{
			if (!session.HasFlag(flag))
			{
				show = false;
				break;
			}
		}
		
		foreach (var flag in hideFlags)
		{
			if (session.HasFlag(flag))
			{
				show = false;
				break;
			}
		}
		
		Visible = show;
		
		if (!show)
		{
			ProcessMode = ProcessModeEnum.Disabled;
		}
		
		if (altSprite != null)
		{
			sprite.SpriteFrames = altSprite;
		}
		
		PlayDirectional(animState, facing);
	}
	
	public void Interact(Player player)
	{
		FaceToward(player.GlobalPosition);
		
		DialogBox box = GetNode<DialogBox>("/root/DialogBox");
		
		if (box.IsOpen)
		{
			return;
		}
		
		box.Play(dialogs, startDialogId, () => AfterDialog(player));
	}
	
	public void FaceToward(Vector2 target)
	{
		Vector2 d = target - GlobalPosition;
		
		if (d == Vector2.Zero)
		{
			return;
		}
		
		facing = d;
		PlayDirectional(animState, facing);
	}
	
	public void PlayDirectional(string state, Vector2 dir)
	{
		string suffix = FacingToSuffix(dir);
		
		string anim = ResolveAnimation(state, suffix, out bool flip) ?? ResolveAnimation("idle", suffix, out flip);
		
		if (anim == null)
		{
			return;
		}
		
		sprite.FlipH = flip;
		
		if (sprite.Animation.ToString() != anim || !sprite.IsPlaying())
		{
			sprite.Play(anim);
		}
	}
	
	public string FacingToSuffix(Vector2 dir)
	{
		int sector = Mathf.RoundToInt(dir.Angle() / (Mathf.Pi / 4f)) & 7;
		return sector switch
		{
			0 => "right",
			1 => "fr_right",
			2 => "front",
			3 => "fr_left",
			4 => "left",
			5 => "bk_left",
			6 => "back",
			7 => "bk_right",
			_ => "front"
		};
	}
	
	private static string[] SuffixFallbacks(string suffix) => suffix switch
	{
		"fr_right" => new[] {"fr_right", "right", "front"},
		"fr_left" => new[] {"fr_left", "front", "left"},
		"bk_right" => new[] {"bk_right", "right", "back"},
		"bk_left" => new[] {"bk_left", "back", "left"},
		_ => new[] {suffix}
	};
	
	private string ResolveAnimation(string state, string suffix, out bool flip)
	{
		flip = false;
		SpriteFrames frames = sprite.SpriteFrames;
		
		foreach (string s in SuffixFallbacks(suffix))
		{
			string dir = s;
			
			if (mirrored && dir.EndsWith("left"))
			{
				dir = dir.Replace("left", "right");
				flip = true;
			}
			else
			{
				flip = false;
			}
			
			string name = $"{state}_{dir}";
			if (frames.HasAnimation(name))
			{
				return name;
			}
		}
		
		flip = false;
		return null;
	}
	
	public virtual void AfterDialog(Player player)
	{
		GameSession session = GetNode<GameSession>("/root/GameSession");
		
		if (isBattleable && encounter != null && (string.IsNullOrEmpty(battleFlag) || session.HasFlag(battleFlag)))
		{
			session.ClearFlag(battleFlag);
			StartBattle(player);
		}
	}
	
	public void StartBattle(Player player)
	{
		GameSession session = GetNode<GameSession>("/root/GameSession");
		session.pendingEncounter = encounter;
		session.returnPath = GetTree().CurrentScene.SceneFilePath;
		session.returnPosition = player.GlobalPosition;
		session.returnFacing = player.facing;
		
		if (encounter != null)
		{
			session.gameMode = GameSession.GameMode.Battle;
			GetTree().ChangeSceneToPacked(battleScene);
		}
		else
		{
			GetTree().ChangeSceneToFile("res://Scenes/battle_scene.tscn");
		}
	}
}
