typedef struct {
    int inSt[256];
    int inTop;
    int outSt[256];
    int outTop;
} MyQueue;

MyQueue* myQueueCreate(void) {
    MyQueue* q = (MyQueue*)calloc(1, sizeof(MyQueue));
    return q;
}

static void myQueueMove(MyQueue* obj) {
    if (obj->outTop == 0) {
        while (obj->inTop > 0) obj->outSt[obj->outTop++] = obj->inSt[--obj->inTop];
    }
}

void myQueuePush(MyQueue* obj, int x) {
    obj->inSt[obj->inTop++] = x;
}

int myQueuePop(MyQueue* obj) {
    myQueueMove(obj);
    return obj->outSt[--obj->outTop];
}

int myQueuePeek(MyQueue* obj) {
    myQueueMove(obj);
    return obj->outSt[obj->outTop - 1];
}

bool myQueueEmpty(MyQueue* obj) {
    return obj->inTop == 0 && obj->outTop == 0;
}

void myQueueFree(MyQueue* obj) {
    free(obj);
}
