package com.example.flappybird;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.view.MotionEvent;
import android.view.SurfaceHolder;
import android.view.SurfaceView;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.Random;

public class GameView extends SurfaceView implements Runnable {

    private Thread gameThread;
    private SurfaceHolder holder;
    private boolean running = false;

    private int screenW, screenH;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Random random = new Random();

    private Bitmap birdBmp;
    private float birdX, birdY, birdVelY;
    private final float GRAVITY = 0.5f;
    private final float FLAP = -9f;
    private final float BIRD_SIZE = 50f;

    private ArrayList<Pipe> pipes;
    private final int PIPE_W = 80;
    private final int PIPE_GAP = 220;
    private final int PIPE_SPEED = 4;
    private int pipeSpawnCounter = 0;
    private final int PIPE_SPAWN_INTERVAL = 90;

    private int groundH = 100;
    private float groundX1, groundX2;

    private int score = 0;
    private enum State { READY, PLAYING, GAME_OVER }
    private State state = State.READY;

    private enum Mode { PLAYER, AI }
    private Mode mode = Mode.PLAYER;
    private int highScore = 0;
    private int totalGames = 0;

    private final RectF modeBtnRect = new RectF();

    public GameView(Context context) {
        super(context);
        holder = getHolder();
        textPaint.setTextAlign(Paint.Align.CENTER);
        birdBmp = BitmapFactory.decodeResource(getResources(), R.drawable.bird_pixel);
    }

    @Override
    protected void onSizeChanged(int w, int h, int oldw, int oldh) {
        super.onSizeChanged(w, h, oldw, oldh);
        screenW = w;
        screenH = h;
        modeBtnRect.set(screenW / 2f - 100, screenH / 2f + 70, screenW / 2f + 100, screenH / 2f + 120);
        initGame();
    }

    private void initGame() {
        birdX = screenW * 0.3f;
        birdY = screenH / 2f;
        birdVelY = 0;
        pipes = new ArrayList<>();
        pipeSpawnCounter = 0;
        score = 0;
        groundX1 = 0;
        groundX2 = screenW;
        state = State.READY;
    }

    private void startGame() {
        birdX = screenW * 0.3f;
        birdY = screenH / 2f;
        birdVelY = FLAP;
        pipes = new ArrayList<>();
        pipeSpawnCounter = 0;
        score = 0;
        groundX1 = 0;
        groundX2 = screenW;
        state = State.PLAYING;
    }

    private void runAI() {
        float targetY = screenH / 3f;

        if (!pipes.isEmpty()) {
            Pipe nextPipe = null;
            for (Pipe p : pipes) {
                if (!p.passed) {
                    nextPipe = p;
                    break;
                }
            }
            if (nextPipe != null) {
                targetY = nextPipe.topH + PIPE_GAP / 2f - 10;
            }
        }

        if (birdY > targetY) {
            birdVelY = FLAP;
        }
    }

    @Override
    public boolean onTouchEvent(MotionEvent event) {
        if (event.getAction() == MotionEvent.ACTION_DOWN) {
            float tx = event.getX();
            float ty = event.getY();

            if (state == State.READY || state == State.GAME_OVER) {
                if (modeBtnRect.contains(tx, ty)) {
                    mode = (mode == Mode.PLAYER) ? Mode.AI : Mode.PLAYER;
                    return true;
                }
                startGame();
                return true;
            }

            if (state == State.PLAYING && mode == Mode.PLAYER) {
                birdVelY = FLAP;
            }
        }
        return true;
    }

    private void update() {
        if (state == State.PLAYING && mode == Mode.AI) {
            runAI();
        }

        if (state != State.PLAYING) {
            if (state == State.GAME_OVER && mode == Mode.AI) {
                try { Thread.sleep(300); } catch (InterruptedException ignored) {}
                startGame();
            }
            return;
        }

        birdVelY += GRAVITY;
        birdY += birdVelY;

        pipeSpawnCounter++;
        if (pipeSpawnCounter >= PIPE_SPAWN_INTERVAL) {
            pipeSpawnCounter = 0;
            int topH = 80 + random.nextInt(Math.max(1, screenH - groundH - PIPE_GAP - 160));
            pipes.add(new Pipe(screenW, topH, PIPE_W, PIPE_GAP, screenH));
        }

        groundX1 -= PIPE_SPEED;
        groundX2 -= PIPE_SPEED;
        if (groundX1 + screenW <= 0) groundX1 = groundX2 + screenW;
        if (groundX2 + screenW <= 0) groundX2 = groundX1 + screenW;

        Iterator<Pipe> it = pipes.iterator();
        while (it.hasNext()) {
            Pipe p = it.next();
            p.x -= PIPE_SPEED;
            p.updateRects();
            if (!p.passed && p.x + PIPE_W < birdX) {
                p.passed = true;
                score++;
            }
            if (p.x + PIPE_W < 0) it.remove();
        }

        if (birdY - BIRD_SIZE / 2 <= 0 || birdY + BIRD_SIZE / 2 >= screenH - groundH) {
            gameOver();
            return;
        }
        RectF birdRect = new RectF(birdX - BIRD_SIZE / 2, birdY - BIRD_SIZE / 2,
                birdX + BIRD_SIZE / 2, birdY + BIRD_SIZE / 2);
        for (Pipe p : pipes) {
            if (RectF.intersects(birdRect, p.topRect) || RectF.intersects(birdRect, p.bottomRect)) {
                gameOver();
                return;
            }
        }
    }

    private void gameOver() {
        state = State.GAME_OVER;
        totalGames++;
        if (score > highScore) highScore = score;
    }

    @Override
    public void run() {
        while (running) {
            if (!holder.getSurface().isValid()) continue;
            update();
            Canvas c = holder.lockCanvas();
            if (c != null) {
                render(c);
                holder.unlockCanvasAndPost(c);
            }
            try { Thread.sleep(16); } catch (InterruptedException ignored) {}
        }
    }

    private void render(Canvas c) {
        for (int i = 0; i < screenH; i++) {
            int r = Math.min(255, (int)(135 + i * 0.05));
            int g = Math.min(255, (int)(206 + i * 0.02));
            int b = Math.max(0, (int)(235 - i * 0.1));
            paint.setColor(Color.rgb(r, g, b));
            c.drawLine(0, i, screenW, i, paint);
        }

        paint.setColor(Color.argb(180, 255, 255, 255));
        drawCloud(c, 60, 80, 60, 25);
        drawCloud(c, 250, 70, 50, 20);
        drawCloud(c, 380, 140, 55, 22);
        drawCloud(c, 120, 160, 45, 18);

        for (Pipe p : pipes) {
            drawPipe(c, p);
        }

        paint.setColor(Color.rgb(222, 203, 164));
        c.drawRect(groundX1, screenH - groundH, groundX1 + screenW, screenH, paint);
        c.drawRect(groundX2, screenH - groundH, groundX2 + screenW, screenH, paint);
        paint.setColor(Color.rgb(139, 69, 19));
        c.drawRect(groundX1, screenH - groundH, groundX1 + screenW, screenH - groundH + 5, paint);
        c.drawRect(groundX2, screenH - groundH, groundX2 + screenW, screenH - groundH + 5, paint);
        for (float gx : new float[]{groundX1, groundX2}) {
            for (int i = 0; i < screenW; i += 30) {
                c.drawLine(gx + i, screenH - groundH + 12, gx + i + 15, screenH - groundH + 12, paint);
            }
        }

        if (birdBmp != null) {
            float bSize = BIRD_SIZE * 1.6f;
            float angle = Math.max(-90, Math.min(30, birdVelY * 3));
            c.save();
            c.rotate(angle, birdX, birdY);
            c.drawBitmap(birdBmp, null,
                    new RectF(birdX - bSize / 2, birdY - bSize / 2, birdX + bSize / 2, birdY + bSize / 2),
                    null);
            c.restore();
        }

        textPaint.setTextAlign(Paint.Align.LEFT);
        textPaint.setTextSize(90);
        textPaint.setColor(Color.argb(180, 0, 0, 0));
        c.drawText(String.valueOf(score), 13, 93, textPaint);
        textPaint.setColor(Color.WHITE);
        c.drawText(String.valueOf(score), 10, 90, textPaint);
        textPaint.setTextAlign(Paint.Align.CENTER);

        textPaint.setTextAlign(Paint.Align.RIGHT);
        textPaint.setTextSize(22);
        textPaint.setColor(Color.argb(180, 0, 0, 0));
        String modeLabel = mode == Mode.AI ? "AI Mode" : "Player Mode";
        c.drawText(modeLabel, screenW - 8, 28, textPaint);
        textPaint.setColor(Color.argb(220, 255, 255, 100));
        c.drawText(modeLabel, screenW - 10, 25, textPaint);
        textPaint.setTextAlign(Paint.Align.CENTER);

        if (state == State.READY) {
            paint.setColor(Color.argb(100, 0, 0, 0));
            c.drawPaint(paint);

            textPaint.setTextSize(50);
            textPaint.setColor(Color.argb(180, 0, 0, 0));
            c.drawText("Flappy Trung", screenW / 2f + 3, screenH / 2f - 107, textPaint);
            textPaint.setColor(Color.WHITE);
            c.drawText("Flappy Trung", screenW / 2f, screenH / 2f - 110, textPaint);

            textPaint.setTextSize(26);
            textPaint.setColor(Color.argb(180, 0, 0, 0));
            c.drawText("Touch to Start", screenW / 2f + 2, screenH / 2f - 38, textPaint);
            textPaint.setColor(Color.WHITE);
            c.drawText("Touch to Start", screenW / 2f, screenH / 2f - 40, textPaint);

            // Mode button
            paint.setColor(Color.argb(150, 255, 255, 255));
            c.drawRoundRect(modeBtnRect, 12, 12, paint);
            paint.setColor(Color.argb(200, 87, 199, 67));
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(3);
            c.drawRoundRect(modeBtnRect, 12, 12, paint);
            paint.setStyle(Paint.Style.FILL);

            textPaint.setTextSize(22);
            textPaint.setColor(Color.argb(180, 0, 0, 0));
            String btnLabel = mode == Mode.PLAYER ? "Switch to AI" : "Switch to Player";
            c.drawText(btnLabel, screenW / 2f + 2, screenH / 2f + 103, textPaint);
            textPaint.setColor(Color.BLACK);
            c.drawText(btnLabel, screenW / 2f, screenH / 2f + 101, textPaint);
        }

        if (state == State.GAME_OVER) {
            paint.setColor(Color.argb(120, 0, 0, 0));
            c.drawPaint(paint);

            textPaint.setTextSize(60);
            textPaint.setColor(Color.argb(180, 200, 0, 0));
            c.drawText("GAME OVER", screenW / 2f + 3, screenH / 2f - 77, textPaint);
            textPaint.setColor(Color.rgb(255, 50, 50));
            c.drawText("GAME OVER", screenW / 2f, screenH / 2f - 80, textPaint);

            textPaint.setTextSize(24);
            String restartLabel = mode == Mode.AI ? "AI Restarting..." : "Touch to Restart";
            textPaint.setColor(Color.argb(180, 0, 0, 0));
            c.drawText(restartLabel, screenW / 2f + 2, screenH / 2f - 8, textPaint);
            textPaint.setColor(Color.WHITE);
            c.drawText(restartLabel, screenW / 2f, screenH / 2f - 10, textPaint);

            textPaint.setTextSize(26);
            textPaint.setColor(Color.argb(180, 0, 0, 0));
            c.drawText("Best: " + highScore, screenW / 2f + 2, screenH / 2f + 52, textPaint);
            textPaint.setColor(Color.argb(220, 255, 255, 100));
            c.drawText("Best: " + highScore, screenW / 2f, screenH / 2f + 50, textPaint);

            // Mode button on game over too
            paint.setColor(Color.argb(150, 255, 255, 255));
            c.drawRoundRect(modeBtnRect, 12, 12, paint);
            paint.setColor(Color.argb(200, 87, 199, 67));
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(3);
            c.drawRoundRect(modeBtnRect, 12, 12, paint);
            paint.setStyle(Paint.Style.FILL);

            textPaint.setTextSize(22);
            textPaint.setColor(Color.argb(180, 0, 0, 0));
            String btnLabel = mode == Mode.PLAYER ? "Switch to AI" : "Switch to Player";
            c.drawText(btnLabel, screenW / 2f + 2, screenH / 2f + 103, textPaint);
            textPaint.setColor(Color.BLACK);
            c.drawText(btnLabel, screenW / 2f, screenH / 2f + 101, textPaint);
        }
    }

    private void drawPipe(Canvas c, Pipe p) {
        float x = p.x;
        float pipeW = PIPE_W;
        float topH = p.topRect.height();

        int bodyColor = Color.rgb(87, 199, 67);
        int darkColor = Color.rgb(60, 160, 40);
        int lightColor = Color.rgb(120, 220, 90);
        int capColor = Color.rgb(87, 199, 67);
        int capDark = Color.rgb(60, 160, 40);
        int capLight = Color.rgb(120, 220, 90);

        float capH = 26;
        float capExtra = 8;

        paint.setColor(bodyColor);
        c.drawRect(x, 0, x + pipeW, topH - capH, paint);
        paint.setColor(darkColor);
        c.drawRect(x, 0, x + 4, topH - capH, paint);
        c.drawRect(x + pipeW - 4, 0, x + pipeW, topH - capH, paint);
        paint.setColor(lightColor);
        c.drawRect(x + 6, 0, x + 10, topH - capH, paint);

        paint.setColor(capColor);
        c.drawRect(x - capExtra, topH - capH, x + pipeW + capExtra, topH, paint);
        paint.setColor(darkColor);
        c.drawRect(x - capExtra, topH - capH, x - capExtra + 4, topH, paint);
        c.drawRect(x + pipeW + capExtra - 4, topH - capH, x + pipeW + capExtra, topH, paint);
        paint.setColor(capLight);
        c.drawRect(x - capExtra + 6, topH - capH, x - capExtra + 10, topH, paint);
        paint.setColor(capDark);
        c.drawRect(x - capExtra - 2, topH - capH - 2, x + pipeW + capExtra + 2, topH - capH, paint);

        float botTop = p.bottomRect.top;
        paint.setColor(bodyColor);
        c.drawRect(x, botTop + capH, x + pipeW, screenH, paint);
        paint.setColor(darkColor);
        c.drawRect(x, botTop + capH, x + 4, screenH, paint);
        c.drawRect(x + pipeW - 4, botTop + capH, x + pipeW, screenH, paint);
        paint.setColor(lightColor);
        c.drawRect(x + 6, botTop + capH, x + 10, screenH, paint);

        paint.setColor(capColor);
        c.drawRect(x - capExtra, botTop, x + pipeW + capExtra, botTop + capH, paint);
        paint.setColor(darkColor);
        c.drawRect(x - capExtra, botTop, x - capExtra + 4, botTop + capH, paint);
        c.drawRect(x + pipeW + capExtra - 4, botTop, x + pipeW + capExtra, botTop + capH, paint);
        paint.setColor(capLight);
        c.drawRect(x - capExtra + 6, botTop, x - capExtra + 10, botTop + capH, paint);
        paint.setColor(capDark);
        c.drawRect(x - capExtra - 2, botTop + capH, x + pipeW + capExtra + 2, botTop + capH + 2, paint);
    }

    private void drawCloud(Canvas c, float x, float y, float w, float h) {
        c.drawOval(new RectF(x, y, x + w, y + h), paint);
        c.drawOval(new RectF(x + w * 0.3f, y - h * 0.3f, x + w * 0.7f, y + h * 1.1f), paint);
    }

    private static class Pipe {
        float x;
        final int topH;
        final int pipeW;
        final int gap;
        final int screenH;
        final RectF topRect = new RectF();
        final RectF bottomRect = new RectF();
        boolean passed = false;

        Pipe(float x, int topH, int pipeW, int gap, int screenH) {
            this.x = x;
            this.topH = topH;
            this.pipeW = pipeW;
            this.gap = gap;
            this.screenH = screenH;
            updateRects();
        }

        void updateRects() {
            topRect.set(x, 0, x + pipeW, topH);
            bottomRect.set(x, topH + gap, x + pipeW, screenH);
        }
    }

    public void resume() {
        running = true;
        gameThread = new Thread(this);
        gameThread.start();
    }

    public void pause() {
        running = false;
        try {
            if (gameThread != null) gameThread.join();
        } catch (InterruptedException ignored) {}
    }
}
