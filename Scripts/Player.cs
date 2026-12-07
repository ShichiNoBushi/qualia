using Godot;
using System;

public partial class Player : CharacterBody2D
{
	[Export] public float speed {get; set;} = 300.0f;
	[Export] public float runMult {get; set;} = 2f;
	public Projector projector {get; set;}
	
	public AnimatedSprite2D sprite;
	public AnimationPlayer animation;
	public bool isRunning = false;
	public string lastAnim;
	public Vector2 facing = Vector2.Down;
	
	public Timer timer;
	
	public bool noEncounter = false;
	public bool warping = false;
	
	public override void _Ready()
	{
		sprite = GetNode<AnimatedSprite2D>("AnimatedSprite2D");
		animation = GetNode<AnimationPlayer>("AnimationPlayer");
		timer = GetNode<Timer>("Timer");
		
		timer.Timeout += OnInvulnerableTimeout;
		
		GameSession session = GetNode<GameSession>("/root/GameSession");
		
		projector = session.playerProjector;
		
		if (session.lastResult == BattleManager.VictoryResult.PlayerWin || session.lastResult == BattleManager.VictoryResult.PlayerEscape)
		{
			if (session.returnPosition != Vector2.Zero)
			{
				GlobalPosition = session.returnPosition;
				facing = session.returnFacing;
			}
			
			SetInvulnerable();
		}
		else if (session.lastResult == BattleManager.VictoryResult.PlayerLose)
		{
			if (session.safePosition != Vector2.Zero && session.safePath == GetTree().CurrentScene.SceneFilePath)
			{
				GlobalPosition = session.safePosition;
				facing = session.safeFacing != Vector2.Zero ? session.safeFacing : Vector2.Down;
				projector?.Recover();
			}
			else
			{
				GD.PrintErr($"Player: invalid safe return position and location path - safe={session.safePosition} current={GetTree().CurrentScene.SceneFilePath}");
			}
		}
		
		/*if (facing != Vector2.Zero)
		{
			if (Mathf.Abs(facing.X) > Mathf.Abs(facing.Y))
			{
				lastAnim = facing.X > 0 ? "idle_right" : "idle_left";
			}
			else
			{
				lastAnim = facing.Y > 0 ? "idle_front" : "idle_back";
			}
			
			sprite.Play(lastAnim);
		}
		else
		{
			sprite.Play("walk_front");
			lastAnim = "walk_front";
		}
		sprite.Pause();*/
		
		UpdateAnimation();
	}

	public override void _PhysicsProcess(double delta)
	{
		// Get the input direction and handle the movement/deceleration.
		// As good practice, you should replace UI actions with custom gameplay actions.
		Vector2 direction = Input.GetVector("ui_left", "ui_right", "ui_up", "ui_down");
		//isRunning = Input.IsActionPressed("run");
		
		if (direction != Vector2.Zero)
		{
			facing = direction;
			Velocity = direction.Normalized() * speed * (isRunning ? runMult : 1f);
			//PlayWalkAnim(direction);
			
		}
		else
		{
			Velocity = Vector2.Zero;
			//sprite.Pause();
		}

		MoveAndSlide();
		UpdateAnimation();
	}
	
	public override void _UnhandledInput(InputEvent e)
	{
		if (!e.IsActionPressed("ui_accept"))
		{
			return;
		}
		
		GD.Print("Player: Accept key pressed.");
		GD.Print($"Player: pos={GlobalPosition} facing={facing} to={GlobalPosition + facing * 32}");
		
		var space = GetWorld2D().DirectSpaceState;
		var query = PhysicsRayQueryParameters2D.Create(GlobalPosition, GlobalPosition + facing * 32f);
		var hit = space.IntersectRay(query);
		
		GD.Print($"Player: hit count={hit.Count}");
		
		if (hit.Count > 0)
		{
			GD.Print($"Player: collider={hit["collider"]} type={hit["collider"].AsGodotObject().GetType()}");
		}
		
		if (hit.Count > 0 && hit["collider"].AsGodotObject() is NPC npc)
		{
			GD.Print("Player: Interact with NPC.");
			npc.Interact(this);
		}
		else if (hit.Count > 0 && hit["collider"].AsGodotObject() is Chest chest)
		{
			GD.Print("Player: Interact with Chest.");
			chest.Interact(this);
		}
		else if (hit.Count > 0 && hit["collider"].AsGodotObject() is Sign sign)
		{
			GD.Print("Player: Interact with Sign");
			sign.Interact(this);
		}
		else
		{
			GD.Print("Player: No interactable present.");
		}
	}
	
	public void OnInvulnerableTimeout()
	{
		animation.Stop();
		noEncounter = false;
	}
	
	public void PlayWalkAnim(Vector2 direction)
	{
		string anim;
		
		if (Mathf.Abs(direction.X) > Mathf.Abs(direction.Y))
		{
			anim = direction.X > 0 ? "walk_right" : "walk_left";
		}
		else
		{
			anim = direction.Y > 0 ? "walk_front" : "walk_back";
		}
		
		if (anim != lastAnim || !sprite.IsPlaying())
		{
			sprite.Play(anim);
			lastAnim = anim;
		}
	}
	
	public void UpdateAnimation()
	{
		string state = Velocity.LengthSquared() < 1f ? "idle" : (isRunning ? "run" : "walk");
		string dir = FacingToSuffix(facing);
		string anim = $"{state}_{dir}";
		
		if (anim != lastAnim)
		{
			sprite.Play(anim);
			lastAnim = anim;
		}
	}
	
	public string FacingToSuffix(Vector2 dir)
	{
		float angle = dir.Angle();
		int sector = Mathf.RoundToInt(angle / (Mathf.Pi / 4f)) & 7;
		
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
	
	public void SetInvulnerable()
	{
		noEncounter = true;
		animation.Play("no_encounter");
		timer.Start();
	}
}
