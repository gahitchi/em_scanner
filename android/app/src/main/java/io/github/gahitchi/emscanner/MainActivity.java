package io.github.gahitchi.emscanner;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.WindowManager;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public final class MainActivity extends Activity implements SensorEventListener {
    private static final int EXPORT = 10;
    private static final int PERIOD_US = 10000;
    private static final int[] TYPES = {
        Sensor.TYPE_MAGNETIC_FIELD, Sensor.TYPE_MAGNETIC_FIELD_UNCALIBRATED,
        Sensor.TYPE_ACCELEROMETER, Sensor.TYPE_GYROSCOPE
    };
    private final Map<Integer, Sensor> sensors = new LinkedHashMap<>();
    private final Set<Integer> registered = new HashSet<>();
    private final Map<Integer, Long> previous = new HashMap<>();
    private final Map<Integer, Long> counts = new HashMap<>();
    private final Map<Integer, Long> first = new HashMap<>();
    private SensorManager manager;
    private TextView field, diagnostics, status, inventory;
    private Button start, stop, export, zero;
    private BufferedWriter writer;
    private File current, last, exporting;
    private long recordRows, badRows, lastUi, started;
    private double magnitude = Double.NaN, reference = Double.NaN;
    private float[] vector;
    private int accuracy;
    private String recordState = "Ready";
    private boolean foreground;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        manager = (SensorManager) getSystemService(SENSOR_SERVICE);
        for (int type : TYPES) {
            Sensor sensor = manager.getDefaultSensor(type);
            if (sensor != null) sensors.put(type, sensor);
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        ScrollView scroll = new ScrollView(this);
        LinearLayout body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        body.setPadding(dp(20),dp(18),dp(20),dp(24));
        body.setBackgroundColor(Color.rgb(15,22,29));
        scroll.addView(body);
        addText(body,"EM Scanner",30);
        addText(body,"P1-Mobile / M1 • Local magnetic measurements",14);
        field = addText(body,"Waiting for magnetometer",25);
        diagnostics = addText(body,"",14);
        zero = button(body,"Set current magnitude as reference",() -> {
            reference = magnitude;
            redraw();
        });
        status = addText(body,"Ready",16);
        start = button(body,"Start recording",this::startCapture);
        stop = button(body,"Stop recording",() -> finishCapture("Stopped"));
        export = button(body,"Export latest CSV",this::chooseExport);
        inventory = addText(body,"",13);
        addText(body,"Phone sensor only. No RF spectrum, source distance, electric-field or biological identification. Keep the phone stationary and unplugged during tests. Recording stops when the app leaves the foreground.",14);
        setContentView(scroll);
        File[] files = getFilesDir().listFiles((dir,name) -> name.startsWith("capture-") && name.endsWith(".csv"));
        if (files != null && files.length > 0) {
            Arrays.sort(files, Comparator.comparingLong(File::lastModified));
            last = files[files.length-1];
        }
        updateControls();
    }

    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }
    private TextView addText(LinearLayout p,String text,int size) {
        TextView t = new TextView(this);
        t.setText(text); t.setTextSize(size); t.setTextColor(Color.rgb(230,239,244));
        t.setPadding(0,dp(9),0,dp(9)); p.addView(t);
        return t;
    }
    private Button button(LinearLayout p,String label,Runnable action) {
        Button b=new Button(this); b.setText(label); b.setOnClickListener(v -> action.run()); p.addView(b); return b;
    }
    @Override protected void onResume() {
        super.onResume();
        foreground=true;
        registered.clear(); previous.clear(); counts.clear(); first.clear();
        magnitude=Double.NaN; vector=null; reference=Double.NaN;
        for (Sensor s:sensors.values()) {
            if (manager.registerListener(this,s,PERIOD_US,0)) registered.add(s.getType());
        }
        StringBuilder info=new StringBuilder("Sensor inventory (requested 100 Hz)\n");
        for (int type:TYPES) {
            Sensor s=sensors.get(type);
            if(s==null) { info.append(type).append(": absent\n"); continue; }
            info.append(s.getName()).append(" | ").append(s.getVendor())
                .append("\n").append(s.getStringType()).append(" | ")
                .append(registered.contains(type)?"active":"registration failed")
                .append("\nResolution ").append(s.getResolution()).append(" | max range ")
                .append(s.getMaximumRange()).append(" | min delay ").append(s.getMinDelay()).append(" µs\n\n");
        }
        inventory.setText(info.toString());
        redraw(); updateControls();
    }
    @Override protected void onPause() {
        foreground=false;
        manager.unregisterListener(this);
        registered.clear();
        if(writer!=null) finishCapture("Stopped: app left foreground");
        super.onPause();
    }
    private boolean magneticAvailable() {
        return registered.contains(Sensor.TYPE_MAGNETIC_FIELD) ||
            registered.contains(Sensor.TYPE_MAGNETIC_FIELD_UNCALIBRATED);
    }
    private int displayType() {
        return registered.contains(Sensor.TYPE_MAGNETIC_FIELD) ?
            Sensor.TYPE_MAGNETIC_FIELD : Sensor.TYPE_MAGNETIC_FIELD_UNCALIBRATED;
    }
    @Override public void onAccuracyChanged(Sensor s,int value) {}
    @Override public void onSensorChanged(SensorEvent event) {
        if(!foreground || !registered.contains(event.sensor.getType())) return;
        int type=event.sensor.getType();
        long received=SystemClock.elapsedRealtimeNanos();
        long timestamp=event.timestamp;
        Long prior=previous.get(type);
        boolean valid=timestamp>0 && (prior==null || timestamp>prior)
            && event.values.length>=(type==Sensor.TYPE_MAGNETIC_FIELD_UNCALIBRATED?6:3);
        for(float v:event.values) valid &= Float.isFinite(v);
        if(valid) {
            previous.put(type,timestamp); first.putIfAbsent(type,timestamp);
            counts.put(type,counts.getOrDefault(type,0L)+1);
            if(type==displayType()) {
                vector=Arrays.copyOf(event.values,3);
                magnitude=Math.sqrt((double)vector[0]*vector[0]+(double)vector[1]*vector[1]+(double)vector[2]*vector[2]);
                accuracy=event.accuracy;
            }
        }
        if(writer!=null) {
            if(!valid) badRows++;
            try {
                StringBuilder row=new StringBuilder();
                row.append(timestamp).append(',').append(received).append(',').append(type).append(',')
                    .append(quote(event.sensor.getName())).append(',').append(quote(event.sensor.getVendor())).append(',')
                    .append(event.sensor.getResolution()).append(',').append(event.sensor.getMaximumRange()).append(',')
                    .append(event.accuracy).append(',').append(valid?1:0).append(',').append(PERIOD_US);
                for(int i=0;i<6;i++) {
                    row.append(',');
                    if(i<event.values.length) row.append(event.values[i]);
                }
                writer.write(row.append('\n').toString()); recordRows++;
            } catch(IOException e) { finishCapture("Write failed; partial recording retained"); }
        }
        if(received-lastUi>=200_000_000L) { lastUi=received; redraw(); }
    }
    private static String quote(String s) { return "\""+s.replace("\"","\"\"")+"\""; }
    private void redraw() {
        if(vector==null) field.setText(magneticAvailable()?"Waiting for magnetic samples":"No magnetic sensor available");
        else {
            field.setText(String.format(Locale.US,"%.3f µT%s\nX %.3f  Y %.3f  Z %.3f µT\n%s",
                magnitude,Double.isFinite(reference)?String.format(Locale.US,"  Δ %+.3f",magnitude-reference):"",
                vector[0],vector[1],vector[2],
                displayType()==Sensor.TYPE_MAGNETIC_FIELD?"Calibrated":"Uncalibrated (bias included)"));
        }
        StringBuilder detail=new StringBuilder("Observed rate (since foreground entry)\n");
        for(int type:registered) {
            long n=counts.getOrDefault(type,0L);
            long span=previous.getOrDefault(type,0L)-first.getOrDefault(type,0L);
            detail.append(sensors.get(type).getStringType()).append(": ");
            if(n>=2 && span>0) detail.append(String.format(Locale.US,"%.1f Hz", (n-1)*1e9/span));
            else detail.append("waiting");
            detail.append(" • ").append(n).append(" valid events\n");
        }
        detail.append("Magnetic accuracy flag: ").append(vector==null?"—":Integer.toString(accuracy));
        diagnostics.setText(detail.toString());
        if(writer!=null) status.setText(String.format(Locale.US,"Recording %.1f s • %d rows • %d invalid",
            (SystemClock.elapsedRealtimeNanos()-started)/1e9,recordRows,badRows));
        else status.setText(recordState+(last!=null?"\nLatest: "+last.getName():""));
        zero.setEnabled(vector!=null);
    }
    private void updateControls() {
        start.setEnabled(foreground && writer==null && magneticAvailable() && exporting==null);
        stop.setEnabled(writer!=null);
        export.setEnabled(writer==null && last!=null && exporting==null);
    }
    private void startCapture() {
        if(writer!=null || !magneticAvailable()) return;
        current=new File(getFilesDir(),"capture-"+System.currentTimeMillis()+".csv");
        try {
            writer=new BufferedWriter(new OutputStreamWriter(new FileOutputStream(current),StandardCharsets.UTF_8),65536);
            writer.write("timestamp_ns,received_ns,sensor_type,sensor_name,vendor,resolution,max_range,accuracy,valid,requested_period_us,v0,v1,v2,v3,v4,v5\n");
            recordRows=0; badRows=0; started=SystemClock.elapsedRealtimeNanos();
            recordState="Recording";
        } catch(IOException e) { finishCapture("Cannot start recording: "+e.getMessage()); }
        updateControls(); redraw();
    }
    private void finishCapture(String message) {
        BufferedWriter closing=writer; writer=null;
        if(closing!=null) {
            try { closing.close(); } catch(IOException e) { message+="; close failed (partial file)"; }
        }
        if(current!=null && current.exists()) last=current;
        current=null;
        recordState=message+" • "+recordRows+" rows, "+badRows+" invalid";
        updateControls(); redraw();
    }
    private void chooseExport() {
        if(last==null || writer!=null || exporting!=null) return;
        exporting=last;
        Intent intent=new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("text/csv");
        intent.putExtra(Intent.EXTRA_TITLE,last.getName());
        updateControls();
        try { startActivityForResult(intent,EXPORT); }
        catch(android.content.ActivityNotFoundException e) {
            exporting=null; recordState="No system file picker"; updateControls(); redraw();
        }
    }
    @Override protected void onActivityResult(int request,int result,Intent data) {
        super.onActivityResult(request,result,data);
        if(request!=EXPORT) return;
        File source=exporting!=null?exporting:last;
        if(result!=RESULT_OK || data==null || data.getData()==null || source==null) {
            exporting=null; updateControls(); return;
        }
        android.net.Uri uri=data.getData();
        exporting=source;
        new Thread(() -> {
            String message;
            try(InputStream in=new FileInputStream(source); OutputStream out=getContentResolver().openOutputStream(uri,"w")) {
                if(out==null) throw new IOException("No output stream");
                byte[] buffer=new byte[32768]; int n;
                while((n=in.read(buffer))!=-1) out.write(buffer,0,n);
                message="Exported "+source.getName();
            } catch(IOException|SecurityException e) { message="Export failed: "+e.getMessage(); }
            final String resultMessage=message;
            runOnUiThread(() -> {
                exporting=null; recordState=resultMessage; updateControls(); redraw();
            });
        },"csv-export").start();
    }
}
