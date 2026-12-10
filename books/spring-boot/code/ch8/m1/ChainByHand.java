import java.util.List;

public class ChainByHand {

    public static void main(String[] args) {
        System.out.println("Canteen open:");
        demo(true);
        System.out.println("Canteen closed:");
        demo(false);
    }

    static void demo(boolean open) {
        List<Layer> layers = List.of(new Timer(), new Hours(open));
        new Chain(layers, 0).pass("POST /orders");
    }
}

interface Layer {
    void run(String request, Chain chain);
}

class Chain {
    private final List<Layer> layers;
    private final int position;

    Chain(List<Layer> layers, int position) {
        this.layers = layers;
        this.position = position;
    }

    void pass(String request) {
        if (position == layers.size()) {
            System.out.println("    handler: order stored");
        } else {
            layers.get(position).run(request, new Chain(layers, position + 1));
        }
    }
}

class Timer implements Layer {
    public void run(String request, Chain chain) {
        long start = System.currentTimeMillis();
        System.out.println("  Timer: request in, " + request);
        chain.pass(request);
        long took = System.currentTimeMillis() - start;
        System.out.println("  Timer: answer out, " + took + " ms");
    }
}

class Hours implements Layer {
    private final boolean open;

    Hours(boolean open) {
        this.open = open;
    }

    public void run(String request, Chain chain) {
        if (!open) {
            System.out.println("    Hours: closed, STOP");
            return;
        }
        System.out.println("    Hours: open, pass on");
        chain.pass(request);
    }
}
