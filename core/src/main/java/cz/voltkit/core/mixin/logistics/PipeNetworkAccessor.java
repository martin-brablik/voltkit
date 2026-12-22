package cz.voltkit.core.mixin.logistics;

import com.logistics.pipe.network.NetworkController;
import com.logistics.pipe.network.PipeNetwork;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(value = PipeNetwork.class, remap = false)
public interface PipeNetworkAccessor {
    @Accessor("controller")
    NetworkController voltkit$getController();
}
